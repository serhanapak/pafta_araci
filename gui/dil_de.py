"""German interface text (English source text -> German).

Terms follow docs/terim_sozlugu.md (Stütze, Wand, Balken, Achse, Layer,
Maßstab, Kalibrierung). Not yet reviewed by a native-speaking engineer.
"""

DE = {
    "{0}. {1} · {2} columns":
        "{0}. {1} · {2} Stützen",
    "untitled plan":
        "Plan ohne Titel",
    " · same title, {0} of {1} from the left":
        " · gleicher Titel, {0} von {1} von links",
    "Unlabeled":
        "Unbeschriftet",
    "Candidate":
        "Kandidat",
    "Source geometry has not been classified as an axis":
        "Quellgeometrie wurde nicht als Achse eingestuft",
    "Inclined line not supported":
        "Geneigte Linie wird nicht unterstützt",
    "Inclined axis geometry not supported":
        "Geneigte Achsgeometrie wird nicht unterstützt",
    "Axis piece joined to a bubble; unresolved":
        "Mit einer Achsblase verbundenes Achsstück; ungeklärt",
    "Header unit not supported":
        "Einheit im Dateikopf wird nicht unterstützt",
    "User calibration":
        "Benutzerkalibrierung",
    "Calibration: several consistent references":
        "Kalibrierung: mehrere übereinstimmende Referenzen",
    "Calibration: single reference":
        "Kalibrierung: eine Referenz",
    "Overlap of vertical outlines not decidable":
        "Überlappung vertikaler Umrisse nicht entscheidbar",
    "Same vertical outline drawn more than once":
        "Derselbe vertikale Umriss mehrfach gezeichnet",
    "System check…":
        "Systemprüfung…",
    "System check":
        "Systemprüfung",
    "Item":
        "Eintrag",
    "Value":
        "Wert",
    "Vertical outlines overlap in plan":
        "Vertikale Umrisse überlappen sich im Grundriss",
    "Vertical elements form separate groups":
        "Vertikale Bauteile bilden getrennte Gruppen",
    "Group is a scaled copy of another":
        "Gruppe ist eine skalierte Kopie einer anderen",
    "Same element layout repeated":
        "Dieselbe Bauteilanordnung wiederholt",
    "Group separation on the threshold":
        "Gruppentrennung auf der Schwelle",
    "Section label differs from drawn section":
        "Querschnittsbeschriftung weicht vom gezeichneten Querschnitt ab",
    "Section labels differ by a common factor":
        "Querschnittsbeschriftungen weichen um einen gemeinsamen Faktor ab",
    "Section labels could not be related to detected elements":
        "Querschnittsbeschriftungen ließen sich erkannten Bauteilen nicht zuordnen",
    "Vertical-element count is an interval":
        "Anzahl der vertikalen Bauteile ist ein Intervall",
    "overlapping outlines: {0} to {1} separate elements":
        "überlappende Umrisse: {0} bis {1} getrennte Bauteile",
    "unknown":
        "unbekannt",
    "{0:.1f} GB":
        "{0:.1f} GB",
    "Low (8 GB class or ≤ 2 cores)":
        "Niedrig (8-GB-Klasse oder ≤ 2 Kerne)",
    "Medium":
        "Mittel",
    "High (≥ 16 GB and ≥ 6 cores)":
        "Hoch (≥ 16 GB und ≥ 6 Kerne)",
    "No OpenGL graphics context (headless or driver missing)":
        "Kein OpenGL-Grafikkontext (ohne Bildschirm oder Treiber fehlt)",
    "software renderer (drawn by the processor)":
        "Software-Renderer (vom Prozessor gezeichnet)",
    "Operating system":
        "Betriebssystem",
    "Python / Qt":
        "Python / Qt",
    "Memory (total / free)":
        "Arbeitsspeicher (gesamt / frei)",
    "Memory used by SCA":
        "Von SCA belegter Speicher",
    "Processor cores":
        "Prozessorkerne",
    "Graphics (GPU)":
        "Grafik (GPU)",
    "Machine class":
        "Geräteklasse",
    "Single-core speed score":
        "Einkern-Geschwindigkeitswert",
    "{0:.1f} million operations/s (compares machines only)":
        "{0:.1f} Millionen Operationen/s (nur zum Vergleich von Rechnern)",
    "Memory of the open drawing":
        "Speicher der offenen Zeichnung",
    "the open drawing is released before another is read":
        "die offene Zeichnung wird freigegeben, bevor eine andere gelesen wird",
    "memory is returned to the system after each analysis":
        "nach jeder Analyse wird Speicher an das System zurückgegeben",
    "the analysis runs at low priority so the window stays responsive":
        "die Analyse läuft mit niedriger Priorität, damit das Fenster bedienbar bleibt",
    "a warning is shown when an analysis may not fit in free memory":
        "eine Warnung erscheint, wenn eine Analyse nicht in den freien Speicher passen könnte",
    "Adaptations in force":
        "Aktive Anpassungen",
    "Graphics use":
        "Grafiknutzung",
    "The drawing is painted by Qt's raster engine on every machine; analysis results never depend on the graphics card.":
        "Die Zeichnung wird auf jedem Rechner mit der Raster-Engine von Qt gezeichnet; Analyseergebnisse hängen nie von der Grafikkarte ab.",
    "Low memory":
        "Wenig Speicher",
    "The analysis of this drawing is expected to need about {0:.1f} GB more memory; {1:.1f} GB is free. The computer may slow down sharply. Close other programs before continuing.\n\nStart the analysis anyway?":
        "Die Analyse dieser Zeichnung braucht voraussichtlich etwa {0:.1f} GB zusätzlichen Speicher; {1:.1f} GB sind frei. Der Rechner kann stark langsamer werden. Schließen Sie vorher andere Programme.\n\nAnalyse trotzdem starten?",
    'Work area':
        'Arbeitsfläche',
    'Switch between light and dark work area':
        'Zwischen heller und dunkler Arbeitsfläche wechseln',
    'source drawing axes':
        'Achsen der Quellzeichnung',
    'estimated from column centres':
        'aus Stützenmitten geschätzt',
    'Whole element inside the region':
        'Element vollständig im Bereich',
    'Whole sheet; carrier blocks flattened':
        'Ganzes Blatt; Trägerblöcke aufgelöst',
    'not reported':
        'nicht angegeben',
    'Conditional pre-screen':
        'Bedingte Vorprüfung',
    'Not assessed':
        'Nicht bewertet',
    'raw CAD units':
        'rohe CAD-Einheiten',
    'single reference':
        'eine Referenz',
    'several consistent references':
        'mehrere übereinstimmende Referenzen',
    'Sheet type':
        'Blattart',
    'Not a formwork plan?':
        'Kein Schalplan?',
    "The sheet's own titles name sections, details or other drawings, not a floor formwork plan (e.g. '{0}'). Choosing a unit by hand analyses it anyway, and the counts will include non-structural shapes such as furniture or stair outlines.":
        "Die Titel des Blattes nennen Schnitte, Details oder andere Zeichnungen, keinen Geschoss-Schalplan (z. B. '{0}'). Wird die Einheit von Hand gewählt, wird trotzdem analysiert, und die Zahlen enthalten nichttragende Formen wie Möbel oder Treppenumrisse.",
    'Theme':
        'Design',
    'Follow the system':
        'System folgen',
    'Light':
        'Hell',
    'Dark':
        'Dunkel',
    'The file was not found. It may have been moved, renamed or deleted.':
        'Die Datei wurde nicht gefunden. Sie wurde möglicherweise verschoben, umbenannt oder gelöscht.',
    'The file cannot be read: no permission. Copy it to a folder you own and open the copy.':
        'Die Datei kann nicht gelesen werden: keine Berechtigung. Kopieren Sie sie in einen eigenen Ordner und öffnen Sie die Kopie.',
    'Not enough memory to read this drawing. Close other programs, or save only the needed plan to a new file.':
        'Nicht genug Arbeitsspeicher für diese Zeichnung. Schließen Sie andere Programme oder speichern Sie nur den benötigten Plan in eine neue Datei.',
    'The DWG file could not be read. Save it as DXF in your CAD program (or run AUDIT / RECOVER first) and open the DXF.':
        'Die DWG-Datei konnte nicht gelesen werden. Speichern Sie sie in Ihrem CAD-Programm als DXF (ggf. zuerst PRÜFUNG / WIEDERHERST) und öffnen Sie die DXF.',
    'The file is damaged or is not a DXF drawing. Run AUDIT / RECOVER in your CAD program, save it again and retry.':
        'Die Datei ist beschädigt oder keine DXF-Zeichnung. Führen Sie in Ihrem CAD-Programm PRÜFUNG / WIEDERHERST aus, speichern Sie neu und versuchen Sie es erneut.',
    'Technical detail:':
        'Technisches Detail:',
    "\nDWG reader: ACadSharp {0}; status {1}; notices {2}; review required={3}\n":
        "\nDWG-Leser: ACadSharp {0}; Status {1}; Hinweise {2}; Prüfung erforderlich={3}\n",
    " Cancellation requested for the running analysis.":
        " Abbruch der laufenden Analyse angefordert.",
    " · ACadSharp · {0} reader notices":
        " · ACadSharp · {0} Hinweise des Lesers",
    "(handle unavailable)":
        "(Handle nicht verfügbar)",
    "(source INSERT handle unavailable)":
        "(Quell-INSERT-Handle nicht verfügbar)",
    "(source handle unavailable)":
        "(Quell-Handle nicht verfügbar)",
    "({0}, {1}) → ({2}, {3}) raw units":
        "({0}; {1}) → ({2}; {3}) Rohwerte",
    "1 · Select region":
        "1 · Bereich wählen",
    "2 · Analyze region":
        "2 · Bereich analysieren",
    ": review the original source geometry and the technical details panel.":
        ": Prüfen Sie die ursprüngliche Quellgeometrie und das Feld mit den technischen Details.",
    "; custom calibration {0}: 1 {1} = {2:.12g} raw CAD units; physical scale is user-supplied, not independently verified":
        "; benutzerdefinierte Kalibrierung {0}: 1 {1} = {2:.12g} CAD-Rohwerte; der physische Maßstab stammt vom Benutzer und ist nicht unabhängig geprüft",
    "; geometry matching tolerances: {0}":
        "; Toleranzen für den Geometrieabgleich: {0}",
    "; physical prescreen: {0}":
        "; physische Vorprüfung: {0}",
    "; text override {0!r}":
        "; Textüberschreibung {0!r}",
    "A CAD drawing is already loading":
        "Eine CAD-Zeichnung wird bereits geladen",
    "A calibration for this same file hash is saved for a different WCS region; it was not loaded.":
        "Für dieselbe Dateiprüfsumme ist eine Kalibrierung für einen anderen WCS-Bereich gespeichert; sie wurde nicht geladen.",
    "A saved calibration exists for an earlier file hash; it was not loaded.":
        "Für eine frühere Dateiprüfsumme ist eine Kalibrierung gespeichert; sie wurde nicht geladen.",
    "A valid SHA-256 digest is required":
        "Eine gültige SHA-256-Prüfsumme ist erforderlich",
    "Absolute uncertainty (same unit)":
        "Absolute Unsicherheit (gleiche Einheit)",
    "Active calibration belongs to a different WCS region; analysis stopped":
        "Die aktive Kalibrierung gehört zu einem anderen WCS-Bereich; Analyse angehalten",
    "Active calibration cleared. Saved calibration history remains available for review.":
        "Aktive Kalibrierung gelöscht. Der gespeicherte Kalibrierverlauf bleibt zur Prüfung verfügbar.",
    "Add checked proposals":
        "Markierte Vorschläge hinzufügen",
    "Add entered reference":
        "Eingegebene Referenz hinzufügen",
    "Add largest consistent group":
        "Größte konsistente Gruppe hinzufügen",
    "Add largest local group":
        "Größte lokale Gruppe hinzufügen",
    "Added {0} drawing-derived proposal(s). Check consistency; these do not establish physical truth.":
        "{0} aus der Zeichnung abgeleitete Vorschläge hinzugefügt. Prüfen Sie die Konsistenz; sie belegen keine physische Richtigkeit.",
    "Adds every usable DIMENSION in the largest numerical-scale group; it does not apply the scale.":
        "Fügt jede nutzbare DIMENSION der größten numerischen Maßstabsgruppe hinzu; der Maßstab wird nicht angewendet.",
    "Adds only usable DIMENSION proposals whose definition points lie in the selected WCS region. This does not apply or physically verify the scale.":
        "Fügt nur nutzbare DIMENSION-Vorschläge hinzu, deren Definitionspunkte im gewählten WCS-Bereich liegen. Der Maßstab wird weder angewendet noch physisch geprüft.",
    "Advanced: enter WCS coordinates manually":
        "Erweitert: WCS-Koordinaten manuell eingeben",
    "Analysis":
        "Analyse",
    "Analysis DXF exported: {0}":
        "Analyse-DXF exportiert: {0}",
    "Analysis cancelled; partial output discarded":
        "Analyse abgebrochen; Teilergebnis verworfen",
    "Analysis complete · candidate semantics and unit warnings are shown below":
        "Analyse abgeschlossen · Kandidatenbedeutung und Einheitenwarnungen werden unten angezeigt",
    "Analysis error":
        "Analysefehler",
    "Analysis failed; details are in the results panel":
        "Analyse fehlgeschlagen; Details im Ergebnisfenster",
    "Analysis handle":
        "Analyse-Handle",
    "Analysis handles":
        "Analyse-Handles",
    "Analysis input does not match the verified source content":
        "Die Analyseeingabe stimmt nicht mit dem geprüften Quellinhalt überein",
    "Analysis input; independent of visibility":
        "Analyseeingabe; unabhängig von der Sichtbarkeit",
    "Analysis layer inputs":
        "Layer für die Analyse",
    "Analysis region changed; previous results were cleared.":
        "Analysebereich geändert; frühere Ergebnisse wurden gelöscht.",
    "Analysis region changed; the previous region calibration was cleared.":
        "Analysebereich geändert; die frühere Bereichskalibrierung wurde gelöscht.",
    "Analysis region selected in WCS coordinates":
        "Analysebereich in WCS-Koordinaten gewählt",
    "Analysis results":
        "Analyseergebnisse",
    "Analysis running in background…":
        "Analyse läuft im Hintergrund…",
    "Analysis stopped":
        "Analyse angehalten",
    "Analysis stopped: calibration references conflict or are insufficient":
        "Analyse angehalten: Kalibrierreferenzen widersprechen sich oder reichen nicht aus",
    "Analysis stopped: unit could not be selected safely":
        "Analyse angehalten: Die Einheit konnte nicht sicher gewählt werden",
    "Analysis-region clipping for display only; the motor supplied a coordinate, not source line endpoints":
        "Zuschnitt auf den Analysebereich nur zur Anzeige; der Analysekern lieferte eine Koordinate, keine Endpunkte einer Quelllinie",
    "Analyze selected region":
        "Gewählten Bereich analysieren",
    "Analyze whole drawing as one floor plan":
        "Gesamte Zeichnung als einen Grundriss analysieren",
    "Apply calibration":
        "Kalibrierung anwenden",
    "Approximate geometry measurement":
        "Näherungsweise Geometriemessung",
    "Approximate label evidence":
        "Näherungsweiser Beschriftungsnachweis",
    "Approximate section-note evidence":
        "Näherungsweiser Nachweis durch Querschnittsangabe",
    "Aspect ratio":
        "Seitenverhältnis",
    "Auto (safe)":
        "Automatisch (sicher)",
    "Automatic":
        "Automatisch",
    "Automatic geometry choice; header recognized":
        "Automatische Geometriewahl; Kopfzeile erkannt",
    "Automatic geometry choice; header unavailable":
        "Automatische Geometriewahl; Kopfzeile nicht verfügbar",
    "Automatic geometry-based selection":
        "Automatische geometriebasierte Wahl",
    "Automatic layer detection":
        "Automatische Layererkennung",
    "Automatic mode stops on unit ambiguity. Explicit units remain identified as user assumptions.":
        "Der automatische Modus hält bei unklarer Einheit an. Explizit gewählte Einheiten bleiben als Benutzerannahme gekennzeichnet.",
    "Automatic unit safety stopped the analysis. Review the source and choose an explicit unit only when appropriate; the resulting report will retain the conflict warning. ":
        "Die automatische Einheitensicherung hat die Analyse angehalten. Prüfen Sie die Quelle und wählen Sie nur dann ausdrücklich eine Einheit, wenn sie zutrifft; der Bericht behält die Konfliktwarnung bei. ",
    "Axes":
        "Achsen",
    "Axis finding":
        "Achsbefund",
    "Axis origin":
        "Achsursprung",
    "Axis symbol":
        "Achssymbol",
    "Axis {0}; source label: {1}":
        "Achse {0}; Quellbeschriftung: {1}",
    "Beam candidate":
        "Balkenkandidat",
    "Beam geometry":
        "Balkengeometrie",
    "Beam geometry {0:03d}":
        "Balkengeometrie {0:03d}",
    "Beam-axis diagnostics":
        "Diagnose Balkenachse",
    "Beams":
        "Balken",
    "Boundary review required":
        "Grenzfallprüfung erforderlich",
    "CAD drawing could not be opened":
        "CAD-Zeichnung konnte nicht geöffnet werden",
    "CAD drawings (*.dxf *.dwg)":
        "CAD-Zeichnungen (*.dxf *.dwg)",
    "CAD load failed":
        "Laden der CAD-Zeichnung fehlgeschlagen",
    "Calibrate":
        "Kalibrieren",
    "Calibrate custom scale…":
        "Benutzerdefinierten Maßstab kalibrieren…",
    "Calibrate drawing scale":
        "Zeichnungsmaßstab kalibrieren",
    "Calibration":
        "Kalibrierung",
    "Calibration analysis region must be finite WCS bounds":
        "Der Analysebereich der Kalibrierung muss endliche WCS-Grenzen haben",
    "Calibration applied and saved for this {0}":
        "Kalibrierung angewendet und gespeichert für: {0}",
    "Calibration applied but could not be saved: {0}":
        "Kalibrierung angewendet, konnte aber nicht gespeichert werden: {0}",
    "Calibration applied; source hash unavailable, so it was not saved":
        "Kalibrierung angewendet; Quellprüfsumme nicht verfügbar, daher nicht gespeichert",
    "Calibration belongs to a selected region; clear it or analyse that region":
        "Die Kalibrierung gehört zu einem gewählten Bereich; löschen Sie sie oder analysieren Sie diesen Bereich",
    "Calibration consistency tolerance":
        "Konsistenztoleranz der Kalibrierung",
    "Calibration history unavailable: {0}":
        "Kalibrierverlauf nicht verfügbar: {0}",
    "Calibration invalid: {0}":
        "Kalibrierung ungültig: {0}",
    "Calibration is inconsistent; analysis stopped":
        "Kalibrierung inkonsistent; Analyse angehalten",
    "Calibration not applied: every reference endpoint must lie inside the selected WCS region.":
        "Kalibrierung nicht angewendet: Jeder Referenzendpunkt muss im gewählten WCS-Bereich liegen.",
    "Calibration point selection cancelled":
        "Punktauswahl für die Kalibrierung abgebrochen",
    "Calibration reference endpoints must lie inside the selected WCS region":
        "Die Endpunkte der Kalibrierreferenzen müssen im gewählten WCS-Bereich liegen",
    "Calibration references":
        "Kalibrierreferenzen",
    "Calibration scope: selected WCS analysis region. Dimensions outside this region remain visible for context and are excluded from bulk proposal actions.":
        "Geltungsbereich der Kalibrierung: gewählter WCS-Analysebereich. Bemaßungen außerhalb bleiben zur Orientierung sichtbar und werden von Sammelaktionen ausgeschlossen.",
    "Calibration status":
        "Kalibrierstatus",
    "Calibration store contains a non-object record":
        "Der Kalibrierspeicher enthält einen Datensatz, der kein Objekt ist",
    "Calibration store contains a non-object reference":
        "Der Kalibrierspeicher enthält eine Referenz, die kein Objekt ist",
    "Calibration store contains an invalid reference: {0}":
        "Der Kalibrierspeicher enthält eine ungültige Referenz: {0}",
    "Calibration store contains an invalid source record":
        "Der Kalibrierspeicher enthält einen ungültigen Quelldatensatz",
    "Calibration store has an unsupported or invalid format":
        "Der Kalibrierspeicher hat ein nicht unterstütztes oder ungültiges Format",
    "Calibration store physical-evidence metadata conflicts":
        "Die Angaben zum physischen Nachweis im Kalibrierspeicher widersprechen sich",
    "Calibration store physical-verification flag is invalid":
        "Das Kennzeichen für die physische Prüfung im Kalibrierspeicher ist ungültig",
    "Calibration store reference has an unsupported source type":
        "Eine Referenz im Kalibrierspeicher hat einen nicht unterstützten Quelltyp",
    "Calibration store reference has invalid WCS coordinates":
        "Eine Referenz im Kalibrierspeicher hat ungültige WCS-Koordinaten",
    "Calibration store reference has invalid physical distance":
        "Eine Referenz im Kalibrierspeicher hat einen ungültigen physischen Abstand",
    "Calibration store reference has invalid uncertainty":
        "Eine Referenz im Kalibrierspeicher hat eine ungültige Unsicherheit",
    "Calibration store reference has invalid unit or source provenance":
        "Eine Referenz im Kalibrierspeicher hat eine ungültige Einheit oder Herkunftsangabe",
    "Calibration store reference is missing required fields":
        "Einer Referenz im Kalibrierspeicher fehlen Pflichtfelder",
    "Calibration was not applied because the selected WCS region changed while the dialog was open.":
        "Die Kalibrierung wurde nicht angewendet, weil sich der gewählte WCS-Bereich geändert hat, während der Dialog geöffnet war.",
    "Cancel active interaction":
        "Aktive Interaktion abbrechen",
    "Cancel analysis":
        "Analyse abbrechen",
    "Cancellation requested; work will stop at the next safe checkpoint and partial results will be discarded":
        "Abbruch angefordert; die Arbeit endet am nächsten sicheren Punkt und Teilergebnisse werden verworfen",
    "Cancelled":
        "Abgebrochen",
    "Category":
        "Kategorie",
    "Class confidence":
        "Klassenkonfidenz",
    "Classification categories; not verified physical member counts":
        "Klassifizierungskategorien; keine geprüften Anzahlen physischer Bauteile",
    "Clear active calibration":
        "Aktive Kalibrierung löschen",
    "Clear calibration":
        "Kalibrierung löschen",
    "Clear the active scale hypothesis and stale analysis; saved calibration history is retained":
        "Aktive Maßstabsannahme und veraltete Analyse löschen; der gespeicherte Kalibrierverlauf bleibt erhalten",
    "Closed axis-bubble cycle {0:03d}":
        "Geschlossener Achssymbol-Zyklus {0:03d}",
    "Closed axis-bubble cycle {0:03d} · {1}":
        "Geschlossener Achssymbol-Zyklus {0:03d} · {1}",
    "Closed source WCS outline; grid label {0} #{1}":
        "Geschlossener WCS-Quellumriss; Achsbeschriftung {0} #{1}",
    "Closed source contour; geometric shape candidate only · raw CAD units":
        "Geschlossene Quellkontur; nur geometrischer Formkandidat · CAD-Rohwerte",
    "Closing after the current read or analysis reaches a safe cancellation checkpoint…":
        "Wird geschlossen, sobald das laufende Lesen oder die Analyse einen sicheren Abbruchpunkt erreicht…",
    "Column candidate":
        "Stützenkandidat",
    "Column-center reference":
        "Referenz Stützenmittelpunkt",
    "Columns":
        "Stützen",
    "Controls source drawing visibility only. Analysis input layers are selected above; analysis overlays are controlled separately in the results panel.":
        "Steuert nur die Sichtbarkeit der Quellzeichnung. Die Eingabelayer der Analyse werden oben gewählt; die Analyseüberlagerungen werden im Ergebnisfenster separat gesteuert.",
    "Coordinate reference {0:03d} · provisional label {1}":
        "Koordinatenreferenz {0:03d} · vorläufige Beschriftung {1}",
    "Coordinates":
        "Koordinaten",
    "Counters":
        "Zähler",
    "DIMENSION {0}; layer {1}; style {2}; {3}{4}; drawing-derived proposal only":
        "DIMENSION {0}; Layer {1}; Stil {2}; {3}{4}; nur aus der Zeichnung abgeleiteter Vorschlag",
    "DIMLFAC={0:g} (effective modelspace factor {1:g})":
        "DIMLFAC={0:g} (wirksamer Modellbereichsfaktor {1:g})",
    "DXF $INSUNITS={0} ({1}); geometric hypothesis: {2}; analysis unit: {3}; geometry and coordinates remain {4}":
        "DXF $INSUNITS={0} ({1}); geometrische Annahme: {2}; Analyseeinheit: {3}; Geometrie und Koordinaten bleiben {4}",
    "DXF definition points; type unsupported":
        "DXF-Definitionspunkte; Typ nicht unterstützt",
    "DXF drawings (*.dxf)":
        "DXF-Zeichnungen (*.dxf)",
    "DXF file to open":
        "Zu öffnende DXF-Datei",
    "DXF type":
        "DXF-Typ",
    "Details":
        "Details",
    "Dim source drawing behind results":
        "Quellzeichnung hinter den Ergebnissen abblenden",
    "Dimension diagnostics":
        "Bemaßungsdiagnose",
    "Dimension-based scale proposals · inspect every group and conflict":
        "Maßstabsvorschläge aus Bemaßungen · jede Gruppe und jeden Konflikt prüfen",
    "Displayed extent":
        "Angezeigte Ausdehnung",
    "Distinct WCS reference spans":
        "Unterschiedliche WCS-Referenzstrecken",
    "Drag a rectangle to select a region in world coordinates":
        "Rechteck ziehen, um einen Bereich in Weltkoordinaten zu wählen",
    "Drawing changed while a read-only working snapshot was being created":
        "Die Zeichnung hat sich beim Erstellen einer schreibgeschützten Arbeitskopie geändert",
    "Drawing changed while it was being loaded; loaded data was discarded":
        "Die Zeichnung hat sich beim Laden geändert; die geladenen Daten wurden verworfen",
    "Drawing content changed during analysis; the result was discarded":
        "Der Zeichnungsinhalt hat sich während der Analyse geändert; das Ergebnis wurde verworfen",
    "Drawing header and geometry disagree on units":
        "Kopfzeile und Geometrie widersprechen sich bei der Einheit",
    "Drawing information":
        "Zeichnungsinformationen",
    "Drawing information…":
        "Zeichnungsinformationen…",
    "Drawing point selection is unavailable until a drawing is loaded.":
        "Die Punktauswahl in der Zeichnung ist erst nach dem Laden einer Zeichnung möglich.",
    "Drawing scale requires unit review":
        "Der Zeichnungsmaßstab erfordert eine Prüfung der Einheit",
    "Drawing-derived section dimensions":
        "Aus der Zeichnung abgeleitete Querschnittsmaße",
    "ESTIMATE · not source CAD":
        "SCHÄTZUNG · keine CAD-Quelle",
    "End support evidence":
        "Nachweis der Endauflagerung",
    "Endpoint and segment-midpoint snaps are available near visible geometry. Dimension proposals are drawing-derived hypotheses, not independent physical proof. {0}":
        "Endpunkt- und Mittelpunktfang sind in der Nähe sichtbarer Geometrie verfügbar. Bemaßungsvorschläge sind aus der Zeichnung abgeleitete Annahmen, kein unabhängiger physischer Nachweis. {0}",
    "Engine layer mapping":
        "Layerzuordnung des Analysekerns",
    "Enter both X and Y coordinates":
        "Geben Sie X- und Y-Koordinate ein",
    "Enter one or more known physical distances between raw WCS points":
        "Einen oder mehrere bekannte physische Abstände zwischen WCS-Rohpunkten eingeben",
    "Enter the source of the independently known physical distance.":
        "Geben Sie die Quelle des unabhängig bekannten physischen Abstands ein.",
    "Error":
        "Fehler",
    "Estimate · {0} column centers":
        "Schätzung · {0} Stützenmittelpunkte",
    "Evidence":
        "Nachweis",
    "Evidence class":
        "Nachweisklasse",
    "Evidence level":
        "Nachweisstufe",
    "Exact geometry measurement":
        "Exakte Geometriemessung",
    "Explicit analysis layer mapping":
        "Explizite Layerzuordnung der Analyse",
    "Explicit user attestation only. Drawing dimensions and DIMLFAC proposals cannot qualify.":
        "Nur ausdrückliche Benutzererklärung. Zeichnungsbemaßungen und DIMLFAC-Vorschläge erfüllen diese Stufe nicht.",
    "Explicitly export unverified column-center references as dashed geometry on the separate AKS_TAHMIN layer":
        "Ungeprüfte Referenzen der Stützenmittelpunkte ausdrücklich als gestrichelte Geometrie auf dem separaten Layer AKS_TAHMIN exportieren",
    "Exploded LINE/TEXT measurement candidates · review source geometry; not calibration proof":
        "Messkandidaten aus aufgelösten LINE/TEXT · Quellgeometrie prüfen; kein Kalibriernachweis",
    "Export analysis DXF":
        "Analyse-DXF exportieren",
    "Export analysis DXF…":
        "Analyse-DXF exportieren…",
    "Export failed":
        "Export fehlgeschlagen",
    "Extent meaning":
        "Bedeutung der Ausdehnung",
    "File":
        "Datei",
    "File: {0}\nDXF version: {1}\n$INSUNITS raw header code: {2!r} (metadata only; no unit inference)\n\nModelspace entities: {3:,}\nDisplayed geometry instances: {4:,}\nDisplayed layers: {5}\nLoad: {6:.3f}s parse + {7:.3f}s scene build\nRSS increase / process peak: {8} / {9} MiB\n\n{10}\nDisplayed types: {11}\n\nNot rendered / unsupported counts: {12}\n\nDisplay limitations: curve tessellation is approximate; text glyphs use local system font metrics; entity linetype/lineweight and some annotative/dynamic block behavior are not fully reproduced. This is a read-only review viewport, not a CAD editor or analysis result.":
        "Datei: {0}\nDXF-Version: {1}\n$INSUNITS-Rohcode der Kopfzeile: {2!r} (nur Metadaten; keine Einheitenableitung)\n\nObjekte im Modellbereich: {3:,}\nAngezeigte Geometrieinstanzen: {4:,}\nAngezeigte Layer: {5}\nLaden: {6:.3f} s Einlesen + {7:.3f} s Szenenaufbau\nRSS-Zuwachs / Prozessspitze: {8} / {9} MiB\n\n{10}\nAngezeigte Typen: {11}\n\nNicht dargestellt / nicht unterstützt: {12}\n\nDarstellungsgrenzen: Kurven werden näherungsweise zerlegt; Textglyphen nutzen lokale Systemschriftmetriken; Linientyp/Linienstärke einzelner Objekte und manches Verhalten beschriftungsabhängiger/dynamischer Blöcke wird nicht vollständig wiedergegeben. Dies ist eine schreibgeschützte Prüfansicht, kein CAD-Editor und kein Analyseergebnis.",
    "Filter layers…":
        "Layer filtern…",
    "Finding":
        "Befund",
    "Fit drawing":
        "Zeichnung einpassen",
    "Fit drawing (F)":
        "Zeichnung einpassen (F)",
    "Floor plans found by their titles (… KALIP PLANI) and the columns above them. Choosing one selects its region; check the frame before analysing.":
        "Grundrisse, gefunden über ihre Titel (… KALIP PLANI) und die Stützen darüber. Die Auswahl wählt den zugehörigen Bereich; prüfen Sie den Rahmen vor der Analyse.",
    "Geometric score={0}; alternatives={1}; alternative geometry={2}; text WCS={3}; text bounds={4}; witness segments={5}; baseline segments={6}; scale intervals={7}; Drawing-internal hypothesis only; independently verify before entering a physical reference.":
        "Geometrischer Wert={0}; Alternativen={1}; alternative Geometrie={2}; Text-WCS={3}; Textgrenzen={4}; Hilfslinien={5}; Maßlinien={6}; Maßstabsintervalle={7}; nur zeichnungsinterne Annahme; vor Eingabe einer physischen Referenz unabhängig prüfen.",
    "Geometric shape":
        "Geometrische Form",
    "Geometric shape confidence":
        "Konfidenz der geometrischen Form",
    "Geometric shape only · physical wall type unverified":
        "Nur geometrische Form · physischer Wandtyp nicht geprüft",
    "Geometric unit evidence is conflicting":
        "Die geometrischen Einheitennachweise widersprechen sich",
    "Geometric unit hypothesis":
        "Geometrische Einheitenannahme",
    "Geometry matching scale warning":
        "Maßstabswarnung des Geometrieabgleichs",
    "Geometry measurement unit":
        "Messeinheit der Geometrie",
    "Grid label":
        "Achsbeschriftung",
    "Grid label WCS":
        "Achsbeschriftung WCS",
    "Grid label handle":
        "Handle der Achsbeschriftung",
    "Grid label layer":
        "Layer der Achsbeschriftung",
    "Group {0} ({1})":
        "Gruppe {0} ({1})",
    "Handle / layer":
        "Handle / Layer",
    "Header $INSUNITS={0} ({1}); this does not verify the selected physical unit.":
        "Kopfzeile $INSUNITS={0} ({1}); dies bestätigt die gewählte physische Einheit nicht.",
    "Header unit":
        "Einheit der Kopfzeile",
    "Header units are unset/unspecified; calibration remains a user hypothesis.":
        "Die Einheit der Kopfzeile ist nicht gesetzt/nicht angegeben; die Kalibrierung bleibt eine Benutzerannahme.",
    "Hide All":
        "Alle ausblenden",
    "Horizontal":
        "Horizontal",
    "I independently verified this distance from an external physical reference":
        "Ich habe diesen Abstand unabhängig anhand einer externen physischen Referenz geprüft",
    "INSERT chain":
        "INSERT-Kette",
    "INSUNITS unset":
        "INSUNITS nicht gesetzt",
    "Information":
        "Information",
    "Initial raw-coordinate view window":
        "Anfängliches Ansichtsfenster (Rohkoordinaten)",
    "Insufficient geometric evidence for selected unit":
        "Unzureichender geometrischer Nachweis für die gewählte Einheit",
    "Known physical distance":
        "Bekannter physischer Abstand",
    "L-shaped contour":
        "L-förmige Kontur",
    "Label references were inconsistent; scale not used":
        "Die Beschriftungsreferenzen waren inkonsistent; Maßstab nicht verwendet",
    "Label rejection diagnostics":
        "Diagnose abgelehnter Beschriftungen",
    "Label scale could not be used: {0}":
        "Beschriftungsmaßstab konnte nicht verwendet werden: {0}",
    "Label scale not used; choose a unit or calibrate manually":
        "Beschriftungsmaßstab nicht verwendet; wählen Sie eine Einheit oder kalibrieren Sie manuell",
    "Layer":
        "Layer",
    "Layers":
        "Layer",
    "Load saved calibration":
        "Gespeicherte Kalibrierung laden",
    "Loaded read-only · {0:.2f}s · {1}":
        "Schreibgeschützt geladen · {0:.2f} s · {1}",
    "Loaded read-only · {0:.2f}s · {1} unsupported/unrendered entity instances · {2}":
        "Schreibgeschützt geladen · {0:.2f} s · {1} nicht unterstützte/nicht dargestellte Objektinstanzen · {2}",
    "Loaded saved references for the exact source path and content hash. Review before applying.":
        "Gespeicherte Referenzen für genau diesen Quellpfad und diese Inhaltsprüfsumme geladen. Vor dem Anwenden prüfen.",
    "Low evidence · not a source axis":
        "Schwacher Nachweis · keine Quellachse",
    "Low-evidence references":
        "Referenzen mit schwachem Nachweis",
    "MINSERT placement":
        "MINSERT-Platzierung",
    "Measurement confidence":
        "Messkonfidenz",
    "Measurement unit basis":
        "Bezugsbasis der Messeinheit",
    "Multi-column axis estimates":
        "Achsschätzungen aus mehreren Stützen",
    "Multiple DIMENSION scale groups occur inside this region; select a spatially coherent subregion or choose references individually.":
        "In diesem Bereich liegen mehrere DIMENSION-Maßstabsgruppen; wählen Sie einen räumlich zusammenhängenden Teilbereich oder die Referenzen einzeln.",
    "Multiple numerical scale groups lie in this region. Select a spatially coherent subregion or choose proposals individually.":
        "In diesem Bereich liegen mehrere numerische Maßstabsgruppen. Wählen Sie einen räumlich zusammenhängenden Teilbereich oder die Vorschläge einzeln.",
    "Next: choose the unit, then Analysis → Select analysis region around one floor plan and Analyze selected region (or Analyze whole drawing if the file is a single plan)":
        "Weiter: Einheit wählen, dann Analyse → Analysebereich wählen um einen Grundriss und Gewählten Bereich analysieren (oder Gesamte Zeichnung analysieren, wenn die Datei nur einen Grundriss enthält)",
    "No analysis result":
        "Kein Analyseergebnis",
    "No calibration references entered":
        "Keine Kalibrierreferenzen eingegeben",
    "No calibration references entered. {0}":
        "Keine Kalibrierreferenzen eingegeben. {0}",
    "No drawing":
        "Keine Zeichnung",
    "No multi-geometry scale group.":
        "Keine Maßstabsgruppe aus mehreren Geometrien.",
    "No result":
        "Kein Ergebnis",
    "No result yet":
        "Noch kein Ergebnis",
    "No successful analysis result is available to export":
        "Kein erfolgreiches Analyseergebnis zum Exportieren vorhanden",
    "No usable DIMENSION reference lies in this region. Use a known local WCS span instead.":
        "In diesem Bereich liegt keine nutzbare DIMENSION-Referenz. Verwenden Sie stattdessen eine bekannte lokale WCS-Strecke.",
    "No usable DIMENSION reference lies inside the selected region; use a known local WCS span instead.":
        "Im gewählten Bereich liegt keine nutzbare DIMENSION-Referenz; verwenden Sie stattdessen eine bekannte lokale WCS-Strecke.",
    "No usable dimension-based scale group was found.":
        "Keine nutzbare Maßstabsgruppe aus Bemaßungen gefunden.",
    "No usable dimension-derived scale proposal was found.":
        "Kein nutzbarer aus Bemaßungen abgeleiteter Maßstabsvorschlag gefunden.",
    "None recorded":
        "Nichts erfasst",
    "Not checked":
        "Nicht geprüft",
    "Not selected":
        "Nicht gewählt",
    "Not stated":
        "Nicht angegeben",
    "Objects":
        "Objekte",
    "One reference; not cross-checked and not physically verified.":
        "Eine Referenz; nicht gegengeprüft und nicht physisch geprüft.",
    "Only DXF and DWG drawings are supported":
        "Nur DXF- und DWG-Zeichnungen werden unterstützt",
    "Open CAD drawing":
        "CAD-Zeichnung öffnen",
    "Open DXF (Ctrl+O)":
        "DXF öffnen (Strg+O)",
    "Open DXF / DWG…":
        "DXF / DWG öffnen…",
    "Open a DXF or DWG before analysis":
        "Öffnen Sie vor der Analyse eine DXF- oder DWG-Datei",
    "Open a drawing before calibrating its scale":
        "Öffnen Sie eine Zeichnung, bevor Sie ihren Maßstab kalibrieren",
    "Original WCS region":
        "Ursprünglicher WCS-Bereich",
    "Original message":
        "Ursprüngliche Meldung",
    "Owner-reviewed project measurements support drawing-derived section dimensions. Independent physical verification and physical prescreens remain separate.":
        "Vom Projektverantwortlichen geprüfte Projektmaße stützen die aus der Zeichnung abgeleiteten Querschnittsmaße. Unabhängige physische Prüfung und physische Vorprüfungen bleiben davon getrennt.",
    "Paired line geometry":
        "Geometrie aus Linienpaar",
    "Paired source LINE handles":
        "Handles des Quell-LINE-Paars",
    "Parent INSERT handle":
        "Handle des übergeordneten INSERT",
    "Physical beam verified":
        "Physischer Balken geprüft",
    "Physical dimensions":
        "Physische Maße",
    "Physical distance":
        "Physischer Abstand",
    "Physical prescreen reason":
        "Grund der physischen Vorprüfung",
    "Physical prescreen status":
        "Status der physischen Vorprüfung",
    "Physical scale confidence":
        "Konfidenz des physischen Maßstabs",
    "Physical section dimensions (scale hypothesis)":
        "Physische Querschnittsmaße (Maßstabsannahme)",
    "Physical type":
        "Physischer Typ",
    "Pick WCS point {0} in the viewport; ESC cancels point selection.":
        "Wählen Sie WCS-Punkt {0} in der Ansicht; Esc bricht die Punktauswahl ab.",
    "Pick point {0} on drawing…":
        "Punkt {0} in der Zeichnung wählen…",
    "Pick point {0}; endpoint/midpoint snaps are active. ESC cancels.":
        "Punkt {0} wählen; End- und Mittelpunktfang aktiv. Esc bricht ab.",
    "Placement ID":
        "Platzierungs-ID",
    "Placement column":
        "Platzierungsspalte",
    "Placement row":
        "Platzierungszeile",
    "Point selection cancelled; calibration references were unchanged.":
        "Punktauswahl abgebrochen; die Kalibrierreferenzen blieben unverändert.",
    "Point {0}":
        "Punkt {0}",
    "Pre-screen: {0}":
        "Vorprüfung: {0}",
    "Properties":
        "Eigenschaften",
    "Property":
        "Eigenschaft",
    "Proximity candidate only":
        "Nur Näherungskandidat",
    "Quit":
        "Beenden",
    "Raw WCS axis endpoints":
        "WCS-Rohendpunkte der Achse",
    "Raw corners WCS":
        "Rohe Eckpunkte WCS",
    "Raw dimensions":
        "Rohmaße",
    "Raw section dimensions":
        "Rohe Querschnittsmaße",
    "Raw span":
        "Rohe Strecke",
    "Raw units per physical unit":
        "Rohwerte je physischer Einheit",
    "Raw world coordinate in the source drawing":
        "Rohe Weltkoordinate in der Quellzeichnung",
    "Raw → candidate":
        "Roh → Kandidat",
    "Re-running with label scale {0}, column layer {1}…":
        "Erneuter Lauf mit Beschriftungsmaßstab {0}, Stützenlayer {1}…",
    "Read-only desktop DXF viewer prototype":
        "Schreibgeschützter DXF-Desktop-Viewer (Prototyp)",
    "Reading CAD drawing…":
        "CAD-Zeichnung wird gelesen…",
    "Reason":
        "Grund",
    "Reason code / text":
        "Begründungscode / -text",
    "Rectangular contour":
        "Rechteckige Kontur",
    "Reference not added: {0}":
        "Referenz nicht hinzugefügt: {0}",
    "Reference source":
        "Referenzquelle",
    "Reference {0}":
        "Referenz {0}",
    "Region":
        "Bereich",
    "Region selection is too small":
        "Bereichsauswahl zu klein",
    "Region set to '{0}'. Check the orange frame, then Analyze selected region.":
        "Bereich auf '{0}' gesetzt. Prüfen Sie den orangefarbenen Rahmen, dann Gewählten Bereich analysieren.",
    "Region: not selected":
        "Bereich: nicht gewählt",
    "Region: whole drawing (single floor plan)":
        "Bereich: gesamte Zeichnung (ein Grundriss)",
    "Regulatory status":
        "Normstatus",
    "Remove selected":
        "Auswahl entfernen",
    "Result":
        "Ergebnis",
    "Review status":
        "Prüfstatus",
    "Run the existing analysis engine without blocking the interface":
        "Vorhandenen Analysekern ausführen, ohne die Oberfläche zu blockieren",
    "Running existing engine…":
        "Vorhandener Analysekern läuft…",
    "SOURCE CAD geometry":
        "QUELL-CAD-Geometrie",
    "Saved calibration record is invalid: {0}":
        "Gespeicherter Kalibrierdatensatz ist ungültig: {0}",
    "Saved references loaded for the exact source path and hash; {0}. Review before applying.":
        "Gespeicherte Referenzen für genau diesen Quellpfad und diese Prüfsumme geladen; {0}. Vor dem Anwenden prüfen.",
    "Scale evidence level":
        "Nachweisstufe des Maßstabs",
    "Scale found in column labels":
        "Maßstab in den Stützenbeschriftungen gefunden",
    "Scale group":
        "Maßstabsgruppe",
    "Scale groups":
        "Maßstabsgruppen",
    "Scale hypotheses (raw/cm)":
        "Maßstabsannahmen (roh/cm)",
    "Scale source":
        "Maßstabsquelle",
    "Scope is determined only from DIMENSION WCS definition points and the selected analysis rectangle.":
        "Der Geltungsbereich wird nur aus den WCS-Definitionspunkten der DIMENSION und dem gewählten Analyserechteck bestimmt.",
    "Scope note: {0} DIMENSION object(s) occur in block definitions and are not included in modelspace scale proposals.":
        "Hinweis zum Geltungsbereich: {0} DIMENSION-Objekte liegen in Blockdefinitionen und werden in Maßstabsvorschläge des Modellbereichs nicht einbezogen.",
    "Section note evidence":
        "Nachweis durch Querschnittsangabe",
    "Section note within notation precision; unresolved":
        "Querschnittsangabe innerhalb der Angabegenauigkeit; ungeklärt",
    "Select a rectangular analysis region first, or use Analysis → Analyze whole drawing as one floor plan":
        "Wählen Sie zuerst einen rechteckigen Analysebereich oder nutzen Sie Analyse → Gesamte Zeichnung als einen Grundriss analysieren",
    "Select analysis region (drag rectangle)":
        "Analysebereich wählen (Rechteck ziehen)",
    "Select analysis region…":
        "Analysebereich wählen…",
    "Select or enter both WCS points A and B before adding this reference.":
        "Wählen oder geben Sie die WCS-Punkte A und B ein, bevor Sie diese Referenz hinzufügen.",
    "Select the source layer used by the {0} analysis. This is independent of source-layer visibility.":
        "Wählen Sie den Quelllayer für die {0}-Analyse. Dies ist unabhängig von der Sichtbarkeit der Quelllayer.",
    "Selected analysis unit":
        "Gewählte Analyseeinheit",
    "Selected source text · handle {0}":
        "Gewählter Quelltext · Handle {0}",
    "Selected unit conflicts with drawing header":
        "Die gewählte Einheit widerspricht der Kopfzeile der Zeichnung",
    "Selected unit differs from geometric hypothesis":
        "Die gewählte Einheit weicht von der geometrischen Annahme ab",
    "Selected {0} · source handle {1}":
        "Gewählt: {0} · Quell-Handle {1}",
    "Selection source":
        "Auswahlquelle",
    "Separate output required":
        "Separate Ausgabe erforderlich",
    "Severity":
        "Schweregrad",
    "Show All":
        "Alle anzeigen",
    "Show or hide {0} analysis overlays; source drawing layers are controlled separately":
        "{0}-Analyseüberlagerungen ein- oder ausblenden; die Layer der Quellzeichnung werden separat gesteuert",
    "Show source drawing":
        "Quellzeichnung anzeigen",
    "Show/hide layer {0}":
        "Layer {0} ein-/ausblenden",
    "Some geometry was excluded by region policy":
        "Ein Teil der Geometrie wurde durch die Bereichsregel ausgeschlossen",
    "Source / provenance":
        "Quelle / Herkunft",
    "Source A={0}; B={1}; calibration A={2}; B={3}; DIMENSION measurement={4}; DIMTYPE={5}; coordinate basis={6}; DIMLFAC raw={7}; effective={8}; raw override={9!r}":
        "Quelle A={0}; B={1}; Kalibrierung A={2}; B={3}; DIMENSION-Messwert={4}; DIMTYPE={5}; Koordinatenbasis={6}; DIMLFAC roh={7}; wirksam={8}; Rohüberschreibung={9!r}",
    "Source WCS outline vertices":
        "Eckpunkte des WCS-Quellumrisses",
    "Source axes":
        "Quellachsen",
    "Source axis":
        "Quellachse",
    "Source axis {0:03d} · {1}":
        "Quellachse {0:03d} · {1}",
    "Source closed-cycle topology":
        "Topologie geschlossener Quellzyklen",
    "Source cycle handles":
        "Handles des Quellzyklus",
    "Source drawing changed after it was loaded; reload before analysis":
        "Die Quellzeichnung wurde nach dem Laden geändert; vor der Analyse neu laden",
    "Source drawing label matched":
        "Beschriftung der Quellzeichnung zugeordnet",
    "Source drawing remains read-only; generated DXF output is temporary":
        "Die Quellzeichnung bleibt schreibgeschützt; die erzeugte DXF-Ausgabe ist temporär",
    "Source drawing semantic candidate":
        "Semantischer Kandidat der Quellzeichnung",
    "Source entity INSERT contexts":
        "INSERT-Kontexte des Quellobjekts",
    "Source entity type":
        "Typ des Quellobjekts",
    "Source geometry supports conflicting standard unit hypotheses. The selected unit remains an analysis assumption, not a verified physical scale.":
        "Die Quellgeometrie stützt widersprüchliche Standardannahmen zur Einheit. Die gewählte Einheit bleibt eine Analyseannahme, kein geprüfter physischer Maßstab.",
    "Source geometry type":
        "Typ der Quellgeometrie",
    "Source geometry {0}{1}; dimensions {2} raw drawing units; {3}":
        "Quellgeometrie {0}{1}; Maße {2} Zeichnungs-Rohwerte; {3}",
    "Source handle":
        "Quell-Handle",
    "Source handle unresolved":
        "Quell-Handle nicht aufgelöst",
    "Source handles":
        "Quell-Handles",
    "Source handles unavailable":
        "Quell-Handles nicht verfügbar",
    "Source label handle":
        "Handle der Quellbeschriftung",
    "Source label layer":
        "Layer der Quellbeschriftung",
    "Source label text":
        "Text der Quellbeschriftung",
    "Source layer visibility is independent":
        "Die Sichtbarkeit der Quelllayer ist unabhängig",
    "Source layers":
        "Quelllayer",
    "Source of the known physical distance":
        "Quelle des bekannten physischen Abstands",
    "Source relation resolved":
        "Quellbeziehung aufgelöst",
    "Source relations":
        "Quellbeziehungen",
    "Source semantic evidence":
        "Semantischer Quellnachweis",
    "Source symbol topology · excluded from beam results":
        "Symboltopologie der Quelle · aus den Balkenergebnissen ausgeschlossen",
    "Source topology review":
        "Prüfung der Quelltopologie",
    "Source topology · excluded from beam candidates":
        "Quelltopologie · aus den Balkenkandidaten ausgeschlossen",
    "Source-axis geometry diagnostics":
        "Diagnose der Quellachsengeometrie",
    "Status":
        "Status",
    "Structural CAD Analyzer — {0}":
        "Structural CAD Analyzer — {0}",
    "Summary":
        "Zusammenfassung",
    "Supporting source handles":
        "Stützende Quell-Handles",
    "T-shaped contour":
        "T-förmige Kontur",
    "Technical axis candidate":
        "Technischer Achskandidat",
    "Technical axis record":
        "Technischer Achsdatensatz",
    "Technical class":
        "Technische Klasse",
    "Technical finding code":
        "Technischer Befundcode",
    "Technical geometry status":
        "Technischer Geometriestatus",
    "Technical region policy":
        "Technische Bereichsregel",
    "Technical shape code":
        "Technischer Formcode",
    "Technical source-label status":
        "Technischer Status der Quellbeschriftung",
    "Text handle / value":
        "Text-Handle / Wert",
    "The active calibration changed; previous analysis results were cleared.":
        "Die aktive Kalibrierung wurde geändert; frühere Analyseergebnisse wurden gelöscht.",
    "The current engine stage completed; no partial result was accepted.":
        "Die laufende Stufe des Analysekerns ist abgeschlossen; kein Teilergebnis wurde übernommen.",
    "The header and geometry-based unit hypothesis disagree. Physical units remain unresolved.":
        "Kopfzeile und geometriebasierte Einheitenannahme widersprechen sich. Die physischen Einheiten bleiben ungeklärt.",
    "The original source entity could not be resolved with sufficient confidence.":
        "Das ursprüngliche Quellobjekt konnte nicht mit ausreichender Sicherheit aufgelöst werden.",
    "The selected analysis unit conflicts with the DXF header. The selected unit was retained; physical units remain unverified.":
        "Die gewählte Analyseeinheit widerspricht der DXF-Kopfzeile. Die gewählte Einheit wurde beibehalten; die physischen Einheiten bleiben ungeprüft.",
    "The selected unit differs from the geometry-based hypothesis. No automatic unit override was applied.":
        "Die gewählte Einheit weicht von der geometriebasierten Annahme ab. Es wurde keine automatische Einheitenkorrektur angewendet.",
    "The source drawing cannot be used as the analysis output target.":
        "Die Quellzeichnung kann nicht als Ziel der Analyseausgabe verwendet werden.",
    "The unit could not be determined automatically, but {0} column labels agree with the drawn shapes at one standard scale:\n\n    Scale: {1}  ({2:g} cm per drawing unit)\n    Column layer: {3}\n    Labels read: {4}\n\nCheck the title block (e.g. 1/50). If it matches, the analysis will use this scale as a calibration. It is read from the drawing, not physically verified; the report keeps that warning.\n\nAnalyse with this scale?":
        "Die Einheit konnte nicht automatisch bestimmt werden, aber {0} Stützenbeschriftungen stimmen in einem Standardmaßstab mit den gezeichneten Formen überein:\n\n    Maßstab: {1}  ({2:g} cm je Zeichnungseinheit)\n    Stützenlayer: {3}\n    Gelesene Beschriftungen: {4}\n\nPrüfen Sie das Schriftfeld (z. B. 1/50). Wenn er übereinstimmt, verwendet die Analyse diesen Maßstab als Kalibrierung. Er ist aus der Zeichnung gelesen, nicht physisch geprüft; der Bericht behält diese Warnung bei.\n\nMit diesem Maßstab analysieren?",
    "There is not enough independent geometry to validate the selected unit. Physical dimensions remain unverified.":
        "Es gibt nicht genug unabhängige Geometrie, um die gewählte Einheit zu bestätigen. Die physischen Maße bleiben ungeprüft.",
    "These are drawing-derived hypotheses, grouped by overlapping display-rounding intervals and distinct source handles; repeated graphics are not independent proof. ":
        "Dies sind aus der Zeichnung abgeleitete Annahmen, gruppiert nach überlappenden Rundungsintervallen der Anzeige und unterschiedlichen Quell-Handles; wiederholte Grafiken sind kein unabhängiger Nachweis. ",
    "This file holds {0} floor plans: pick one in the Plan list of the Analysis toolbar (analysing the whole file as one plan is meaningless)":
        "Diese Datei enthält {0} Grundrisse: Wählen Sie einen in der Planliste der Analyse-Werkzeugleiste (die ganze Datei als einen Grundriss zu analysieren ist sinnlos)",
    'This file holds one floor plan beside other titled drawings (sections, details, tables): pick it in the Plan list of the Analysis toolbar so that only the plan is analysed':
        'Diese Datei enthält einen Grundriss neben weiteren betitelten Zeichnungen (Schnitte, Details, Tabellen): wählen Sie ihn in der Planliste der Analyse-Werkzeugleiste, damit nur der Grundriss analysiert wird',
    "This vertical geometry is an analysis candidate; its physical structural type is unresolved.":
        "Diese vertikale Geometrie ist ein Analysekandidat; ihr physischer Tragwerkstyp ist ungeklärt.",
    "Topology evidence":
        "Topologischer Nachweis",
    "U-shaped contour":
        "U-förmige Kontur",
    "UNIT AMBIGUOUS · automatic unit selection stopped":
        "EINHEIT UNKLAR · automatische Einheitenwahl angehalten",
    "UNIT AMBIGUOUS — automatic analysis stopped; no unit was inferred":
        "EINHEIT UNKLAR — automatische Analyse angehalten; keine Einheit abgeleitet",
    "UNIT UNVERIFIED · DXF $INSUNITS={0} ({1}); header metadata does not verify physical units":
        "EINHEIT UNGEPRÜFT · DXF $INSUNITS={0} ({1}); die Kopfzeilenangabe bestätigt keine physischen Einheiten",
    "UNIT: CALIBRATION INCONSISTENT — analysis stopped":
        "EINHEIT: KALIBRIERUNG INKONSISTENT — Analyse angehalten",
    "UNIT: not analyzed":
        "EINHEIT: nicht analysiert",
    "Uncertain":
        "Unklar",
    "Uncertainty":
        "Unsicherheit",
    "Unclassified source-axis geometry":
        "Nicht klassifizierte Quellachsengeometrie",
    "Unit":
        "Einheit",
    "Unit confidence":
        "Einheitenkonfidenz",
    "Unit confidence details":
        "Details zur Einheitenkonfidenz",
    "Unit safety":
        "Einheitensicherung",
    "Unit selection and DXF header conflict remain visible here":
        "Einheitenwahl und Konflikt mit der DXF-Kopfzeile bleiben hier sichtbar",
    "Unit status code":
        "Einheitenstatuscode",
    "Unit status unavailable — analysis failed":
        "Einheitenstatus nicht verfügbar — Analyse fehlgeschlagen",
    "Unit status: not analyzed":
        "Einheitenstatus: nicht analysiert",
    "Unresolved":
        "Ungeklärt",
    "Use when the file contains a single floor plan only (no sections or details); no region selection needed":
        "Verwenden, wenn die Datei nur einen einzigen Grundriss enthält (keine Schnitte oder Details); keine Bereichswahl nötig",
    "User-selected unit":
        "Vom Benutzer gewählte Einheit",
    "User-selected unit agrees with header":
        "Die vom Benutzer gewählte Einheit stimmt mit der Kopfzeile überein",
    "User-selected unit conflicts with header":
        "Die vom Benutzer gewählte Einheit widerspricht der Kopfzeile",
    "User-selected unit conflicts with header and geometry hypothesis":
        "Die vom Benutzer gewählte Einheit widerspricht der Kopfzeile und der geometrischen Annahme",
    "User-selected unit; header unit unknown":
        "Vom Benutzer gewählte Einheit; Einheit der Kopfzeile unbekannt",
    "User-supplied calibration is an explicit scale hypothesis. WCS coordinates and geometry remain raw; INSUNITS conflicts and physical-check restrictions remain active. Physical evidence is user-attested, not software-audited.":
        "Eine vom Benutzer gelieferte Kalibrierung ist eine ausdrückliche Maßstabsannahme. WCS-Koordinaten und Geometrie bleiben roh; INSUNITS-Konflikte und Einschränkungen der physischen Prüfung bleiben aktiv. Der physische Nachweis ist eine Benutzererklärung, nicht von der Software geprüft.",
    "Vertical":
        "Vertikal",
    "Vertical candidate {0:03d} · {1}":
        "Vertikaler Kandidat {0:03d} · {1}",
    "Vertical classes: columns {0}":
        "Vertikale Klassen: Stützen {0}",
    "Vertical geometry":
        "Vertikale Geometrie",
    "Vertical geometry paths: {0} column-path records + {1} dedicated-wall-path records; {2} unique vertical geometries. Beam pairs {3} geometric + {4} uncertain; Axis motor separately: {5} vertical / {6} horizontal ({7})":
        "Pfade vertikaler Geometrie: {0} Datensätze aus dem Stützenpfad + {1} Datensätze aus dem Wandpfad; {2} eindeutige vertikale Geometrien. Balkenpaare {3} geometrisch + {4} unklar; Achsenkern separat: {5} vertikal / {6} horizontal ({7})",
    "Vertical-element class requires review":
        "Die Klasse des vertikalen Bauteils erfordert eine Prüfung",
    "View":
        "Ansicht",
    "View tools":
        "Ansichtswerkzeuge",
    "WCS aligned definition points":
        "Ausgerichtete WCS-Definitionspunkte",
    "WCS closed outline; paired source LINEs {0}; grid-label TEXT #{1}; not classified as a beam":
        "Geschlossener WCS-Umriss; Quell-LINE-Paar {0}; Achsbeschriftung TEXT #{1}; nicht als Balken klassifiziert",
    "WCS coordinate {0}; source geometry":
        "WCS-Koordinate {0}; Quellgeometrie",
    "WCS coordinate {0}; supporting columns {1}; support spread {2}":
        "WCS-Koordinate {0}; stützende Stützen {1}; Streuung der Stützen {2}",
    "WCS coordinates; raw drawing units":
        "WCS-Koordinaten; Zeichnungs-Rohwerte",
    "WCS point {0}":
        "WCS-Punkt {0}",
    "WCS region: {0:.3f}, {1:.3f} — {2:.3f}, {3:.3f}":
        "WCS-Bereich: {0:.3f}, {1:.3f} — {2:.3f}, {3:.3f}",
    "WCS span":
        "WCS-Strecke",
    "WCS witness points projected along OCS dimension direction":
        "Entlang der OCS-Bemaßungsrichtung projizierte WCS-Hilfspunkte",
    "Wait for or cancel the current analysis before changing the region.":
        "Warten Sie, bis die laufende Analyse beendet ist, oder brechen Sie sie ab, bevor Sie den Bereich ändern.",
    "Wait for or cancel the running analysis before clearing calibration.":
        "Warten Sie, bis die laufende Analyse beendet ist, oder brechen Sie sie ab, bevor Sie die Kalibrierung löschen.",
    "Wait for the current analysis to finish before opening another drawing":
        "Warten Sie, bis die laufende Analyse beendet ist, bevor Sie eine andere Zeichnung öffnen",
    "Wall candidates":
        "Wandkandidaten",
    "Wall shape {0:03d} · {1}":
        "Wandform {0:03d} · {1}",
    "Wall-shape candidate":
        "Wandformkandidat",
    "Wall-type candidate":
        "Wandtypkandidat",
    "Walls":
        "Wände",
    "Warning":
        "Warnung",
    "Whole drawing = one plan":
        "Gesamte Zeichnung = ein Grundriss",
    "Witness + baseline handles":
        "Handles von Hilfs- und Maßlinien",
    "Write estimated axes to DXF (AKS_TAHMIN)":
        "Geschätzte Achsen in DXF schreiben (AKS_TAHMIN)",
    "X {0:,.3f}   Y {1:,.3f}   (raw drawing units)":
        "X {0:,.3f}   Y {1:,.3f}   (Zeichnungs-Rohwerte)",
    "X —   Y —   (raw drawing units)":
        "X —   Y —   (Zeichnungs-Rohwerte)",
    "Zoom in":
        "Vergrößern",
    "Zoom in (+)":
        "Vergrößern (+)",
    "Zoom out":
        "Verkleinern",
    "Zoom out (−)":
        "Verkleinern (−)",
    "bbox {0}, {1} — {2}, {3} raw units":
        "Begrenzungsrahmen {0}; {1} — {2}; {3} Rohwerte",
    "boundary review {0}":
        "Grenzfallprüfung {0}",
    "display text unavailable":
        "Anzeigetext nicht verfügbar",
    "free WCS point · no snap within 14 screen pixels":
        "freier WCS-Punkt · kein Fang innerhalb von 14 Bildschirmpixeln",
    "no detail heading":
        "keine Detailüberschrift",
    "non-finite WCS definition point":
        "nicht endlicher WCS-Definitionspunkt",
    "non-finite dimension measurement or projected point":
        "nicht endlicher Bemaßungswert oder projizierter Punkt",
    "non-positive or non-finite dimension data":
        "nicht positive oder nicht endliche Bemaßungsdaten",
    "original definition points retained":
        "ursprüngliche Definitionspunkte beibehalten",
    "owner-reviewed drawing scale":
        "vom Projektverantwortlichen geprüfter Zeichnungsmaßstab",
    "section note {0} #{1}":
        "Querschnittsangabe {0} #{1}",
    "selected region and exact source hash":
        "gewählter Bereich und exakte Quellprüfsumme",
    "unrepresentable dimension scale proposal":
        "nicht darstellbarer Maßstabsvorschlag aus Bemaßung",
    "unverified scale hypothesis":
        "ungeprüfte Maßstabsannahme",
    "user-attested external references":
        "vom Benutzer erklärte externe Referenzen",
    "virtual/no handle":
        "virtuell/kein Handle",
    "wall candidates {0}":
        "Wandkandidaten {0}",
    "whole drawing and exact source hash":
        "gesamte Zeichnung und exakte Quellprüfsumme",
    "zero DIMLFAC cannot produce a usable length proposal":
        "DIMLFAC null ergibt keinen nutzbaren Längenvorschlag",
    "{0} dimension-derived scale group(s) are listed; none is applied.":
        "{0} aus Bemaßungen abgeleitete Maßstabsgruppen aufgeführt; keine angewendet.",
    "{0} distinct WCS spans; numerical consistency only, not physical verification.":
        "{0} unterschiedliche WCS-Strecken; nur numerische Konsistenz, keine physische Prüfung.",
    "{0} distinct references are user-attested as externally verified. The software has not independently audited those sources.":
        "{0} unterschiedliche Referenzen wurden vom Benutzer als extern geprüft erklärt. Die Software hat diese Quellen nicht unabhängig geprüft.",
    "{0} errors, {1} warnings, {2} notes. Counts are geometric candidates, not verified members.":
        "{0} Fehler, {1} Warnungen, {2} Hinweise. Die Zahlen sind geometrische Kandidaten, keine geprüften Bauteile.",
    "{0} multi-geometry groups; largest: {1}":
        "{0} Gruppen aus mehreren Geometrien; größte: {1}",
    "{0} paired beams ({1} with a source label)":
        "{0} Balkenpaare ({1} mit Quellbeschriftung)",
    "{0} plans found — choose…":
        "{0} Grundrisse gefunden — wählen…",
    "{0} to review":
        "{0} zu prüfen",
    "{0} vertical elements: ":
        "{0} vertikale Bauteile: ",
    "{0} wall candidates":
        "{0} Wandkandidaten",
    "{0} {1}: {2} independent source geometry / {3} labels":
        "{0} {1}: {2} unabhängige Quellgeometrie / {3} Beschriftungen",
    "{0} · source label {1} · physical member unverified":
        "{0} · Quellbeschriftung {1} · physisches Bauteil nicht geprüft",
    "{0}: 1 {1} = {2:.12g} raw CAD units. Raw WCS geometry is unchanged. {3}":
        "{0}: 1 {1} = {2:.12g} CAD-Rohwerte. Die rohe WCS-Geometrie bleibt unverändert. {3}",
    "{0}: conflicting or insufficient references. Analysis will not run.":
        "{0}: widersprüchliche oder unzureichende Referenzen. Die Analyse wird nicht ausgeführt.",
    "Language / Dil":
        "Sprache / Language",
    "Wait for the current reading or analysis to finish before changing the language.":
        "Warten Sie, bis das laufende Lesen oder die Analyse beendet ist, bevor Sie die Sprache ändern.",
    "Interface language for this run (tr, en, de, fr, it, es or sv); read at start-up":
        "Sprache der Oberfläche für diesen Lauf (tr, en, de, fr, it, es oder sv); wird beim Start gelesen",
    "Use":
        "Verwenden",
    "On":
        "Ein",
    "{0} columns":
        "{0} Stützen",
    "UNIT: CUSTOM {0} · {1:.8g} raw/unit":
        "EINHEIT: BENUTZERDEFINIERT {0} · {1:.8g} roh/Einheit",
    "UNIT: CUSTOM {0} · {1:.8g} raw/unit · {2}":
        "EINHEIT: BENUTZERDEFINIERT {0} · {1:.8g} roh/Einheit · {2}",
    "{0} · {1} · {2:,} displayed{3}":
        "{0} · {1} · {2:,} angezeigt{3}",
    "UNIT: {0} · {1} · {2}":
        "EINHEIT: {0} · {1} · {2}",
    "none":
        "keine",
    "unavailable":
        "nicht verfügbar",
    "unresolved":
        "ungeklärt",
    "Displayed category":
        "Angezeigte Kategorie",
    "Displayed result":
        "Angezeigtes Ergebnis",
    "Displayed evidence":
        "Angezeigter Nachweis",
    "Source handle(s)":
        "Quell-Handle(s)",
    "Display details":
        "Anzeigedetails",
    "Please upload only the reinforced-concrete formwork plan of a single floor. Uploading architectural plans, sections, rebar details or mixed sheets may lead to incorrect analysis results.\n\nPrepare the plan in AutoCAD as a separate DWG/DXF file (WBLOCK). Then open it: File → Open DXF / DWG… (Ctrl+O), a recent file, or drag a .dxf / .dwg file here.":
        "Bitte laden Sie nur den Stahlbeton-Schalplan eines einzelnen Geschosses hoch. Das Hochladen von Architekturplänen, Schnitten, Bewehrungsdetails oder gemischten Blättern kann zu fehlerhaften Analyseergebnissen führen.\n\nBereiten Sie den Plan in AutoCAD als eigene DWG/DXF-Datei vor (WBLOCK). Öffnen Sie ihn dann: Datei → DXF / DWG öffnen… (Strg+O), eine zuletzt geöffnete Datei, oder ziehen Sie eine .dxf- / .dwg-Datei hierher.",
    "Recent files":
        "Zuletzt geöffnet",
    "Export element list (CSV)…":
        "Bauteilliste exportieren (CSV)…",
    "Columns, walls and beams with labels, sizes and classes, for a spreadsheet":
        "Stützen, Wände und Balken mit Beschriftung, Maßen und Klasse, für eine Tabellenkalkulation",
    "CSV tables (*.csv)":
        "CSV-Tabellen (*.csv)",
    "{0} elements written to {1}":
        "{0} Bauteile geschrieben nach {1}",
    "Search results: label, class, handle… (Ctrl+F)":
        "Ergebnisse durchsuchen: Beschriftung, Klasse, Handle… (Strg+F)",
    "Search results":
        "Ergebnisse durchsuchen",
    "Help":
        "Hilfe",
    "User guide…":
        "Benutzerhandbuch…",
    "User guide":
        "Benutzerhandbuch",
    "Close":
        "Schließen",
    "◀ Previous uncertain":
        "◀ Vorheriger unklarer",
    "Next uncertain ▶":
        "Nächster unklarer ▶",
    "Go to the previous uncertain item (Shift+F3)":
        "Zum vorherigen unklaren Eintrag (Shift+F3)",
    "Go to the next uncertain item (F3)":
        "Zum nächsten unklaren Eintrag (F3)",
    "Next uncertain item":
        "Nächster unklarer Eintrag",
    "Previous uncertain item":
        "Vorheriger unklarer Eintrag",
    "No uncertain items in the results":
        "Keine unklaren Einträge in den Ergebnissen",
    "Uncertain item {0} of {1}":
        "Unklarer Eintrag {0} von {1}",
    "{0} s":
        "{0} s",
    "{0} min {1} s":
        "{0} min {1} s",
    "{0} · {1} · {2}":
        "{0} · {1} · {2}",
    "{0} {1}":
        "{0} {1}",
    "reading the drawing":
        "Zeichnung wird gelesen",
    "columns":
        "Stützen",
    "walls":
        "Wände",
    "beams":
        "Balken",
    "classifying columns and walls":
        "Stützen und Wände werden klassifiziert",
    "axes":
        "Achsen",
    "writing the result":
        "Ergebnis wird geschrieben",
    "Check":
        "Prüfung",
    "You marked this result as correct":
        "Sie haben dieses Ergebnis als richtig markiert",
    "You marked this result as wrong":
        "Sie haben dieses Ergebnis als falsch markiert",
    "Not checked yet: right-click, or Ctrl+1 correct / Ctrl+2 wrong":
        "Noch nicht geprüft: Rechtsklick oder Strg+1 richtig / Strg+2 falsch",
    "Select a result row first":
        "Zuerst eine Ergebniszeile wählen",
    "This row has no source handle; it cannot be marked":
        "Diese Zeile hat kein Quell-Handle; sie kann nicht markiert werden",
    "The check could not be saved: {0}":
        "Die Prüfung konnte nicht gespeichert werden: {0}",
    "Checked results in this drawing: {0} correct, {1} wrong":
        "Geprüfte Ergebnisse in dieser Zeichnung: {0} richtig, {1} falsch",
    "Mark as correct (Ctrl+1)":
        "Als richtig markieren (Strg+1)",
    "Mark as wrong (Ctrl+2)":
        "Als falsch markieren (Strg+2)",
    "Clear check mark (Ctrl+0)":
        "Prüfmarke entfernen (Strg+0)",
    "Mark result as correct":
        "Ergebnis als richtig markieren",
    "Mark result as wrong":
        "Ergebnis als falsch markieren",
    "Clear check mark":
        "Prüfmarke entfernen",
    "Open error log folder":
        "Fehlerprotokoll-Ordner öffnen",
    "The error log folder could not be created: {0}":
        "Der Ordner für das Fehlerprotokoll konnte nicht angelegt werden: {0}",
    "Could not open error log folder":
        "Fehlerprotokoll-Ordner konnte nicht geöffnet werden",
    "The system file manager did not open this folder:\n{0}\n\nUse Copy path to open it manually.":
        "Der Dateimanager hat diesen Ordner nicht geöffnet:\n{0}\n\nÖffnen Sie ihn manuell mit Pfad kopieren.",
    "Copy path":
        "Pfad kopieren",
    "Export check marks (JSON)…":
        "Prüfmarken exportieren (JSON)…",
    "Your correct/wrong marks for this drawing, without file names, as ground truth":
        "Ihre Richtig/Falsch-Marken für diese Zeichnung, ohne Dateinamen, als Referenzdaten (Ground Truth)",
    "No check marks for this drawing yet":
        "Für diese Zeichnung gibt es noch keine Prüfmarken",
    "JSON files (*.json)":
        "JSON-Dateien (*.json)",
    "{0} check marks written to {1}":
        "{0} Prüfmarken geschrieben nach {1}",
    "Quick start…":
        "Schnellstart…",
    "Quick start":
        "Schnellstart",
    "Keyboard and mouse…":
        "Tastatur und Maus…",
    "Keyboard and mouse":
        "Tastatur und Maus",
    "1. Open a DXF or DWG (Ctrl+O, Recent files, or drag it onto the window). The source is never changed.\n2. A file with a single plan can use Whole drawing = one plan. If the sheet holds several floor plans, pick one in the Plan list; otherwise use 1 · Select region and drag a rectangle around one floor plan.\n3. Press 2 · Analyze region. If the unit is unclear (e.g. a 1/50 sheet drawn in paper metres), the program offers the scale it reads from the column labels; accept it only if it matches the title block.\n4. Read the Summary row first. Double-click a result row to zoom to it; Ctrl+F searches the results.\n5. File → Export element list (CSV) gives a spreadsheet; Export analysis DXF gives the marked drawing.\n\nEvery class is a candidate found from geometry and labels; an engineer checks it before use.":
        "1. Öffnen Sie eine DXF- oder DWG-Datei (Strg+O, Zuletzt geöffnet oder per Ziehen auf das Fenster). Die Quelle wird nie verändert.\n2. Bei einer Datei mit nur einem Grundriss kann Gesamte Zeichnung = ein Grundriss verwendet werden. Enthält das Planblatt mehrere Grundrisse, wählen Sie einen in der Planliste; andernfalls mit 1 · Bereich wählen ein Rechteck um einen Grundriss ziehen.\n3. Klicken Sie auf 2 · Bereich analysieren. Ist die Einheit unklar (z. B. ein 1/50-Plan in Papiermetern), bietet das Programm den aus den Stützenbeschriftungen gelesenen Maßstab an; akzeptieren Sie ihn nur, wenn er zum Schriftfeld passt.\n4. Lesen Sie zuerst die Zeile Zusammenfassung. Doppelklick auf eine Ergebniszeile zoomt dorthin; Strg+F durchsucht die Ergebnisse.\n5. Datei → Bauteilliste exportieren (CSV) liefert eine Tabelle; Analyse-DXF exportieren liefert die markierte Zeichnung.\n\nJede Klasse ist ein aus Geometrie und Beschriftungen gefundener Kandidat; vor der Verwendung prüft sie ein Ingenieur.",
    "Ctrl+O  open drawing\nF  fit drawing\n+ / −  zoom\nMouse wheel  zoom at the pointer\nMiddle button drag  pan\nEsc  cancel the current interaction\nCtrl+F  search results\nDouble-click a result  zoom to the element\nF3 / Shift+F3  next / previous uncertain item\nCtrl+1 / Ctrl+2 / Ctrl+0  mark the result correct / wrong, clear the mark\nF1  user guide\nCtrl+Q  quit":
        "Strg+O  Zeichnung öffnen\nF  Zeichnung einpassen\n+ / −  vergrößern / verkleinern\nMausrad  am Mauszeiger zoomen\nMittlere Maustaste ziehen  verschieben\nEsc  aktuelle Interaktion abbrechen\nStrg+F  Ergebnisse durchsuchen\nDoppelklick auf ein Ergebnis  zum Bauteil zoomen\nF3 / Shift+F3  nächster / vorheriger unklarer Eintrag\nStrg+1 / Strg+2 / Strg+0  Ergebnis richtig / falsch markieren, Marke entfernen\nF1  Benutzerhandbuch\nStrg+Q  beenden",
    "Show only this layer":
        "Nur diesen Layer anzeigen",
    "Show only these {0} layers":
        "Nur diese {0} Layer anzeigen",
    "Design code":
        "Bemessungsnorm",
    "TBDY 2018 (Turkish Building Earthquake Code)":
        "TBDY 2018 (Türkische Erdbebenvorschrift für Gebäude)",
    "EN 1998-1:2004 (Eurocode 8, experimental)":
        "EN 1998-1:2004 (Eurocode 8, experimentell)",
    "Wall definition and minimum column prescreen thresholds; applies to the next analysis":
        "Wanddefinition und Schwellenwerte der Mindest-Stützenvorprüfung; gilt ab der nächsten Analyse",
    "Design code: {0}. It applies to the next analysis.":
        "Bemessungsnorm: {0}. Sie gilt ab der nächsten Analyse.",
    "({0:.12g}, {1:.12g}) WCS · manual":
        "({0:.12g}, {1:.12g}) WCS · manuell",
    "{0} snap · {1} · {2}":
        "{0}fang · {1} · {2}",
    "Endpoint":
        "End",
    "Midpoint":
        "Mittelpunkt",
    "label {0}: {1} #{2}":
        "Beschriftung {0}: {1} #{2}",
    ", {0} uncertain":
        ", {0} unklar",
    "uncertain {0}":
        "unklar {0}",
    "DIMENSION {0}; layer {1}; unresolved DIMLFAC":
        "DIMENSION {0}; Layer {1}; DIMLFAC nicht aufgelöst",
    "Beam layer from beam labels: {0} ({1} of {2} beam labels sit next to two parallel lines spaced by their width on this layer). It is selected together with the scale.":
        "Balken-Layer aus den Balkenbeschriftungen: {0} ({1} von {2} Beschriftungen liegen auf diesem Layer neben zwei parallelen Linien im Abstand ihrer Breite). Er wird zusammen mit dem Maßstab gewählt.",

    'Development build': 'Entwicklungsversion',
    'Loading application modules…': 'Anwendungsmodule werden geladen…',
    'Restoring preferences…': 'Einstellungen werden wiederhergestellt…',
    'Preparing workspace…': 'Arbeitsbereich wird vorbereitet…',
    'About SCA': 'Über SCA',
    'macOS did not provide an accessible display. Open Structural CAD Analyzer from Finder in your normal desktop session.': 'macOS hat keinen zugänglichen Bildschirm bereitgestellt. Öffnen Sie Structural CAD Analyzer über den Finder in Ihrer normalen Desktop-Sitzung.',
    'Drawing region':
        'Zeichnungsbereich',
    'Scale stated by labels':
        'Von Beschriftungen angegebener Maßstab',
    "No scale could be suggested for the whole sheet. In this drawing region the column labels indicate the scale {0} (column layer '{1}', {2} matches). Select this region as the analysis region and run the analysis again; the suggestion applies to that region only. Region corners: {3}":
        "Für das gesamte Blatt konnte kein Maßstab vorgeschlagen werden. In diesem Zeichnungsbereich zeigen die Stützenbeschriftungen den Maßstab {0} (Stützenlayer '{1}', {2} Treffer). Wählen Sie diesen Bereich als Analysebereich und starten Sie die Analyse erneut; der Vorschlag gilt nur für diesen Bereich. Eckpunkte des Bereichs: {3}",
    '{0} drawing regions state a scale — choose…':
        '{0} Zeichnungsbereiche geben einen Maßstab an — auswählen…',
    'Region · {0} · {1} matches':
        'Bereich · {0} · {1} Treffer',
    'Wait until the drawing has loaded':
        'Warten Sie, bis die Zeichnung geladen ist',
    'Unit evidence':
        'Einheitennachweis',
    'not stated':
        'nicht angegeben',
    'The DXF header says {0}, but the measured column sizes indicate {1}. This conflict is not resolved automatically.':
        'Der DXF-Header gibt {0} an, die gemessenen Stützenmaße deuten jedoch auf {1}. Dieser Widerspruch wird nicht automatisch aufgelöst.',
    'The verified column sizes point to different units, so no unit is chosen automatically.':
        'Die geprüften Stützenmaße deuten auf verschiedene Einheiten; es wird keine Einheit automatisch gewählt.',
    'Columns are drawn only with separate lines; the unit is not inferred from lines alone.':
        'Stützen sind nur mit einzelnen Linien gezeichnet; die Einheit wird nicht allein aus Linien abgeleitet.',
    'The DXF header states a unit that automatic selection does not support.':
        'Der DXF-Header gibt eine Einheit an, die die automatische Auswahl nicht unterstützt.',
    'Automatic selection needs at least {0} independent column sections, one of them a verified rectangle; this drawing area gave {1}.':
        'Die automatische Auswahl braucht mindestens {0} unabhängige Stützenquerschnitte, davon ein geprüftes Rechteck; dieser Zeichnungsbereich lieferte {1}.',
    'The verified sizes do not fit the column size range in any supported unit.':
        'Die geprüften Maße passen in keiner unterstützten Einheit in den Bereich für Stützenmaße.',
    'What you can do: if you know the drawing unit, choose it in the Unit list and run the analysis again (the report keeps this warning); or calibrate the scale from a known distance; or select a region that contains more labelled columns.':
        'Was Sie tun können: Wenn Sie die Zeichnungseinheit kennen, wählen Sie sie in der Einheitenliste und starten Sie die Analyse erneut (der Bericht behält diese Warnung); oder kalibrieren Sie den Maßstab anhand eines bekannten Abstands; oder wählen Sie einen Bereich mit mehr beschrifteten Stützen.',
    'Header: {0} · Geometry: {1} · Sources: {2}/{3}':
        'Header: {0} · Geometrie: {1} · Quellen: {2}/{3}',
    'Unit indicated by geometry':
        'Von der Geometrie angezeigte Einheit',
    'Independent column sections':
        'Unabhängige Stützenquerschnitte',
    'Verified samples':
        'Geprüfte Proben',
    'Stop code':
        'Stoppcode',
    'Finding group':
        'Befundgruppe',
    '{0} findings · {1} distinct source handles. Double-click to list them.':
        '{0} Befunde · {1} verschiedene Quell-Handles. Doppelklicken, um sie aufzulisten.',
    'Findings':
        'Befunde',
    'Distinct source handles':
        'Verschiedene Quell-Handles',
    'The drawing changed on disk while the language was changed; previous results were discarded.':
        'Die Zeichnung wurde während des Sprachwechsels auf dem Datenträger geändert; frühere Ergebnisse wurden verworfen.',
    'Language':
        'Sprache',
    'Results carried over':
        'Ergebnisse übernommen',
    "These results were computed before the language change. Their codes and labels follow the new language; the engine's own reasons stay in the language the analysis ran in. Run the analysis again to have them in the new language.":
        'Diese Ergebnisse wurden vor dem Sprachwechsel berechnet. Codes und Bezeichnungen folgen der neuen Sprache; die eigenen Begründungen der Analyse bleiben in der Sprache, in der sie lief. Führen Sie die Analyse erneut aus, um sie in der neuen Sprache zu erhalten.',
    'Results carried over to the new language; engine reasons keep the language of the analysis.':
        'Ergebnisse in die neue Sprache übernommen; die Begründungen der Analyse behalten deren Sprache.',
    'The carried results do not belong to the reopened drawing or analysis region; they were discarded. Run the analysis again.':
        'Die übernommenen Ergebnisse gehören nicht zur neu geöffneten Zeichnung oder zum Analysebereich; sie wurden verworfen. Führen Sie die Analyse erneut aus.',
    'The drawing could not be opened again after the language change; previous results were discarded.':
        'Die Zeichnung konnte nach dem Sprachwechsel nicht erneut geöffnet werden; frühere Ergebnisse wurden verworfen.',
    'missing or unreadable':
        'fehlt oder ist nicht lesbar',
    'Export refused':
        'Export abgelehnt',
    'The drawing on disk is no longer the version this output belongs to (analysed SHA-256 {0}…, on disk: {1}). Nothing was written. Open the drawing again and run the analysis on the current file.':
        'Die Zeichnung auf dem Datenträger ist nicht mehr die Version, zu der diese Ausgabe gehört (analysierte SHA-256 {0}…, auf dem Datenträger: {1}). Es wurde nichts geschrieben. Öffnen Sie die Zeichnung erneut und führen Sie die Analyse an der aktuellen Datei aus.',
    'Source file':
        'Quelldatei',
    'Results belong to the previous version':
        'Ergebnisse gehören zur vorherigen Version',
    'The file on disk changed after the analysis (analysed SHA-256 {0}…, on disk: {1}). These results belong to the previous version of the file; exports are disabled. Open the drawing again and run the analysis on the current file.':
        'Die Datei auf dem Datenträger hat sich nach der Analyse geändert (analysierte SHA-256 {0}…, auf dem Datenträger: {1}). Diese Ergebnisse gehören zur vorherigen Version der Datei; der Export ist deaktiviert. Öffnen Sie die Zeichnung erneut und führen Sie die Analyse an der aktuellen Datei aus.',
    'Results belong to the previous version of the file (analysed SHA-256 {0}…); exports are disabled.':
        'Die Ergebnisse gehören zur vorherigen Version der Datei (analysierte SHA-256 {0}…); der Export ist deaktiviert.',
    'shown':
        'angezeigt',
    'not resolved in viewport':
        'in der Ansicht nicht aufgelöst',
    ' · four source LINEs; closed WCS contour':
        ' · vier Quell-LINEs; geschlossene WCS-Kontur',
    'no approximate label or note':
        'keine nahe Beschriftung oder Notiz',
    'source tag {0} #{1} · {2}':
        'Quellbeschriftung {0} #{1} · {2}',
    '{0} undecided geometries: beams {1}, vertical elements {2}, label-free wall candidates {3}; in two lists {4}; also decided elsewhere {5}':
        '{0} unentschiedene Geometrien: Balken {1}, vertikale Bauteile {2}, unbeschriftete Wandkandidaten {3}; in zwei Listen {4}; anderswo entschieden {5}',
    'Competing hypotheses':
        'Konkurrierende Hypothesen',
    'Beam uncertainty rate':
        'Unsicherheitsquote Balken',
    'Vertical uncertainty rate':
        'Unsicherheitsquote vertikale Bauteile',
    'Uncertain inventory':
        'Unsicherheitsinventar',
    'Each record needs human review; none is a verified member or a decided non-member':
        'Jeder Eintrag erfordert eine menschliche Prüfung; keiner ist ein bestätigtes Bauteil oder ein entschiedenes Nicht-Bauteil',
    'One record per source geometry across every result list':
        'Ein Eintrag je Quellgeometrie über alle Ergebnislisten',
    'Report keys':
        'Berichtsschlüssel',
    # Finding codes that reached the results table untranslated (Beta 3 language audit).
    'Axis label not matched':
        'Achsbeschriftung nicht zugeordnet',
    'Layers not recognised automatically':
        'Nicht automatisch erkannte Layer',
    'Whole drawing analysed as one plan':
        'Gesamte Zeichnung als ein Grundriss analysiert',
    'Beam or wall: not distinguishable':
        'Balken oder Wand: nicht unterscheidbar',
    'Yes':
        'Ja',
    'No':
        'Nein',
    'Conditional scale hypothesis':
        'Bedingte Maßstabshypothese',
    'Unverified dimension':
        'Nicht verifiziertes Maß',
    'Exact geometry':
        'Exakte Geometrie',
    'Not enough free disk space. Free some space or choose another drive, then export again.':
        'Nicht genügend freier Speicherplatz. Geben Sie Speicher frei oder wählen Sie ein anderes Laufwerk und exportieren Sie erneut.',
    'No permission to write in this folder. Choose a folder you own, e.g. Documents.':
        'Keine Schreibberechtigung für diesen Ordner. Wählen Sie einen eigenen Ordner, z. B. Dokumente.',
    'The folder does not exist or is not reachable. Choose another folder.':
        'Der Ordner existiert nicht oder ist nicht erreichbar. Wählen Sie einen anderen Ordner.',
    'The file could not be written.':
        'Die Datei konnte nicht geschrieben werden.',
    'Nothing else was changed; an existing file with this name was kept.':
        'Sonst wurde nichts geändert; eine vorhandene Datei mit diesem Namen blieb erhalten.',
    'Choose a .dxf or .dwg file. Other formats (PDF, images, text) cannot be analysed; save the plan as DXF in your CAD program first.':
        'Wählen Sie eine .dxf- oder .dwg-Datei. Andere Formate (PDF, Bilder, Text) können nicht analysiert werden; speichern Sie den Plan zuerst in Ihrem CAD-Programm als DXF.',
    'The file is empty (0 bytes). It may still be copying or downloading; wait until it is complete, or save it again in your CAD program.':
        'Die Datei ist leer (0 Byte). Sie wird vielleicht noch kopiert oder heruntergeladen; warten Sie, bis sie vollständig ist, oder speichern Sie sie in Ihrem CAD-Programm erneut.',
    'The file is empty (0 bytes).':
        'Die Datei ist leer (0 Byte).',
    'Unit ambiguous':
        'Einheit unklar',
    'Calibration invalid':
        'Kalibrierung ungültig',
    'unrecognized':
        'nicht erkannt',
    'unitless':
        'ohne Einheit',
    'inches':
        'Zoll',
    'feet':
        'Fuß',
    'miles':
        'Meilen',
    'unsupported code':
        'nicht unterstützter Code',
    'unset':
        'nicht gesetzt',
    'European drawings (also the sample plans demo_IT, demo_ES and demo_SV): choose Analysis → Design code → EN 1998-1 before analysing; European beam labels and wall layer names are recognised only under that profile.':
        'Europäische Zeichnungen (auch die Beispielpläne demo_IT, demo_ES und demo_SV): zuerst Analyse → Bemessungsnorm → EN 1998-1 wählen; europäische Balkenbeschriftungen und Wand-Layernamen werden nur in diesem Profil erkannt.',
}
