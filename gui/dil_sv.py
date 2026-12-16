"""Swedish interface text (English source text -> Swedish).

Terms follow docs/terim_sozlugu.md (verified multilingual table).
Strings without an entry fall back to English. Not yet reviewed by a native-speaking engineer.
"""

SV = {
    "{0}. {1} · {2} columns":
        "{0}. {1} · {2} pelare",
    "untitled plan":
        "plan utan rubrik",
    " · same title, {0} of {1} from the left":
        " · samma rubrik, {0} av {1} från vänster",
    "Unlabeled":
        "Omärkt",
    "Candidate":
        "Kandidat",
    "Source geometry has not been classified as an axis":
        "Källgeometrin har inte klassats som axel",
    "Inclined line not supported":
        "Lutande linje stöds inte",
    "Inclined axis geometry not supported":
        "Lutande axelgeometri stöds inte",
    "Axis piece joined to a bubble; unresolved":
        "Axeldel ansluten till en axelbubbla; olöst",
    "Header unit not supported":
        "Enheten i filhuvudet stöds inte",
    "User calibration":
        "Användarkalibrering",
    "Calibration: several consistent references":
        "Kalibrering: flera samstämmiga referenser",
    "Calibration: single reference":
        "Kalibrering: en referens",
    "Overlap of vertical outlines not decidable":
        "Överlappning av vertikala konturer kan inte avgöras",
    "Same vertical outline drawn more than once":
        "Samma vertikala kontur ritad flera gånger",
    "System check…":
        "Systemkontroll…",
    "System check":
        "Systemkontroll",
    "Item":
        "Post",
    "Value":
        "Värde",
    "Vertical outlines overlap in plan":
        "Vertikala konturer överlappar i plan",
    "Vertical elements form separate groups":
        "Vertikala element bildar skilda grupper",
    "Group is a scaled copy of another":
        "Grupp är en skalad kopia av en annan",
    "Same element layout repeated":
        "Samma elementuppställning upprepas",
    "Group separation on the threshold":
        "Gruppseparation på tröskeln",
    "Section label differs from drawn section":
        "Tvärsnittsetiketten avviker från ritat tvärsnitt",
    "Section labels differ by a common factor":
        "Tvärsnittsetiketter avviker med en gemensam faktor",
    "Section labels could not be related to detected elements":
        "Tvärsnittsetiketter kunde inte kopplas till detekterade element",
    "Vertical-element count is an interval":
        "Antalet vertikala element är ett intervall",
    "overlapping outlines: {0} to {1} separate elements":
        "överlappande konturer: {0} till {1} separata element",
    "unknown":
        "okänt",
    "{0:.1f} GB":
        "{0:.1f} GB",
    "Low (8 GB class or ≤ 2 cores)":
        "Låg (8 GB-klass eller ≤ 2 kärnor)",
    "Medium":
        "Medel",
    "High (≥ 16 GB and ≥ 6 cores)":
        "Hög (≥ 16 GB och ≥ 6 kärnor)",
    "No OpenGL graphics context (headless or driver missing)":
        "Ingen OpenGL-grafikkontext (utan skärm eller drivrutin saknas)",
    "software renderer (drawn by the processor)":
        "programvarurenderare (ritas av processorn)",
    "Operating system":
        "Operativsystem",
    "Python / Qt":
        "Python / Qt",
    "Memory (total / free)":
        "Minne (totalt / ledigt)",
    "Memory used by SCA":
        "Minne som SCA använder",
    "Processor cores":
        "Processorkärnor",
    "Graphics (GPU)":
        "Grafik (GPU)",
    "Machine class":
        "Datorklass",
    "Single-core speed score":
        "Hastighetspoäng för en kärna",
    "{0:.1f} million operations/s (compares machines only)":
        "{0:.1f} miljoner operationer/s (jämför bara datorer)",
    "Memory of the open drawing":
        "Minne för den öppna ritningen",
    "the open drawing is released before another is read":
        "den öppna ritningen släpps innan en annan läses",
    "memory is returned to the system after each analysis":
        "minnet lämnas tillbaka till systemet efter varje analys",
    "the analysis runs at low priority so the window stays responsive":
        "analysen körs med låg prioritet så att fönstret fortsätter att svara",
    "a warning is shown when an analysis may not fit in free memory":
        "en varning visas när en analys kanske inte ryms i ledigt minne",
    "Adaptations in force":
        "Aktiva anpassningar",
    "Graphics use":
        "Grafikanvändning",
    "The drawing is painted by Qt's raster engine on every machine; analysis results never depend on the graphics card.":
        "Ritningen målas av Qts rastermotor på alla datorer; analysresultaten beror aldrig på grafikkortet.",
    "Low memory":
        "Lite minne",
    "The analysis of this drawing is expected to need about {0:.1f} GB more memory; {1:.1f} GB is free. The computer may slow down sharply. Close other programs before continuing.\n\nStart the analysis anyway?":
        "Analysen av den här ritningen väntas behöva cirka {0:.1f} GB mer minne; {1:.1f} GB är ledigt. Datorn kan bli mycket långsam. Stäng andra program innan du fortsätter.\n\nStarta analysen ändå?",
    'Work area':
        'Arbetsyta',
    'Switch between light and dark work area':
        'Växla mellan ljus och mörk arbetsyta',
    'source drawing axes':
        'källritningens axlar',
    'estimated from column centres':
        'uppskattade från pelarnas mittpunkter',
    'Whole element inside the region':
        'Elementet helt inom området',
    'Whole sheet; carrier blocks flattened':
        'Hela ritningen; bärande block upplösta',
    'not reported':
        'ej angivet',
    'Conditional pre-screen':
        'Villkorad förgranskning',
    'Not assessed':
        'Ej bedömd',
    'raw CAD units':
        'råa CAD-enheter',
    'single reference':
        'en referens',
    'several consistent references':
        'flera samstämmiga referenser',
    'Sheet type':
        'Ritningstyp',
    'Not a formwork plan?':
        'Inte en formplan?',
    "The sheet's own titles name sections, details or other drawings, not a floor formwork plan (e.g. '{0}'). Choosing a unit by hand analyses it anyway, and the counts will include non-structural shapes such as furniture or stair outlines.":
        "Ritningens egna rubriker anger sektioner, detaljer eller andra ritningar, inte en bjälklagsplan (t.ex. '{0}'). Väljs enheten för hand görs analysen ändå, och antalen tar med icke bärande former som möbler eller trappkonturer.",
    'Theme':
        'Tema',
    'Follow the system':
        'Följ systemet',
    'Light':
        'Ljust',
    'Dark':
        'Mörkt',
    'The file was not found. It may have been moved, renamed or deleted.':
        'Filen hittades inte. Den kan ha flyttats, bytt namn eller tagits bort.',
    'The file cannot be read: no permission. Copy it to a folder you own and open the copy.':
        'Filen kan inte läsas: behörighet saknas. Kopiera den till en egen mapp och öppna kopian.',
    'Not enough memory to read this drawing. Close other programs, or save only the needed plan to a new file.':
        'Det finns inte tillräckligt med minne för ritningen. Stäng andra program eller spara bara den plan som behövs i en ny fil.',
    'The DWG file could not be read. Save it as DXF in your CAD program (or run AUDIT / RECOVER first) and open the DXF.':
        'DWG-filen kunde inte läsas. Spara den som DXF i ditt CAD-program (kör vid behov först AUDIT / RECOVER) och öppna DXF-filen.',
    'The file is damaged or is not a DXF drawing. Run AUDIT / RECOVER in your CAD program, save it again and retry.':
        'Filen är skadad eller inte en DXF-ritning. Kör AUDIT / RECOVER i ditt CAD-program, spara om och försök igen.',
    'Technical detail:':
        'Teknisk detalj:',
    "\nDWG reader: ACadSharp {0}; status {1}; notices {2}; review required={3}\n":
        "\nDWG-läsare: ACadSharp {0}; status {1}; meddelanden {2}; granskning krävs={3}\n",
    " Cancellation requested for the running analysis.":
        " Avbrott begärt för den pågående analysen.",
    " · ACadSharp · {0} reader notices":
        " · ACadSharp · {0} meddelanden från läsaren",
    "(handle unavailable)":
        "(handle saknas)",
    "(source INSERT handle unavailable)":
        "(källans INSERT-handle saknas)",
    "(source handle unavailable)":
        "(källans handle saknas)",
    "({0}, {1}) → ({2}, {3}) raw units":
        "({0}; {1}) → ({2}; {3}) råenheter",
    "1 · Select region":
        "1 · Välj område",
    "2 · Analyze region":
        "2 · Analysera område",
    ": review the original source geometry and the technical details panel.":
        ": granska den ursprungliga källgeometrin och panelen med tekniska detaljer.",
    "; custom calibration {0}: 1 {1} = {2:.12g} raw CAD units; physical scale is user-supplied, not independently verified":
        "; anpassad kalibrering {0}: 1 {1} = {2:.12g} CAD-råenheter; den fysiska skalan kommer från användaren och är inte oberoende kontrollerad",
    "; geometry matching tolerances: {0}":
        "; toleranser för geometrisk matchning: {0}",
    "; physical prescreen: {0}":
        "; fysisk förgranskning: {0}",
    "; text override {0!r}":
        "; ersättningstext {0!r}",
    "A CAD drawing is already loading":
        "En CAD-ritning håller redan på att läsas in",
    "A calibration for this same file hash is saved for a different WCS region; it was not loaded.":
        "En kalibrering för samma filhash är sparad för ett annat WCS-område; den lästes inte in.",
    "A saved calibration exists for an earlier file hash; it was not loaded.":
        "Det finns en sparad kalibrering för en tidigare filhash; den lästes inte in.",
    "A valid SHA-256 digest is required":
        "En giltig SHA-256-kontrollsumma krävs",
    "Absolute uncertainty (same unit)":
        "Absolut osäkerhet (samma enhet)",
    "Active calibration belongs to a different WCS region; analysis stopped":
        "Den aktiva kalibreringen hör till ett annat WCS-område; analysen stoppades",
    "Active calibration cleared. Saved calibration history remains available for review.":
        "Den aktiva kalibreringen rensades. Historiken över sparade kalibreringar finns kvar.",
    "Add checked proposals":
        "Lägg till markerade förslag",
    "Add entered reference":
        "Lägg till inmatad referens",
    "Add largest consistent group":
        "Lägg till den största konsekventa gruppen",
    "Add largest local group":
        "Lägg till den största lokala gruppen",
    "Added {0} drawing-derived proposal(s). Check consistency; these do not establish physical truth.":
        "{0} förslag från ritningen lades till. Kontrollera att de stämmer; de visar inte den fysiska verkligheten.",
    "Adds every usable DIMENSION in the largest numerical-scale group; it does not apply the scale.":
        "Lägger till alla användbara mått (DIMENSION) i den största numeriska skalgruppen; skalan tillämpas inte.",
    "Adds only usable DIMENSION proposals whose definition points lie in the selected WCS region. This does not apply or physically verify the scale.":
        "Lägger bara till användbara DIMENSION-förslag vars definitionspunkter ligger i det valda WCS-området. Skalan tillämpas inte och kontrolleras inte fysiskt.",
    "Advanced: enter WCS coordinates manually":
        "Avancerat: ange WCS-koordinater manuellt",
    "Analysis":
        "Analys",
    "Analysis DXF exported: {0}":
        "Analys-DXF exporterad: {0}",
    "Analysis cancelled; partial output discarded":
        "Analysen avbröts; delresultat kasserades",
    "Analysis complete · candidate semantics and unit warnings are shown below":
        "Analysen är klar · kandidatelement och enhetsvarningar visas nedan",
    "Analysis error":
        "Analysfel",
    "Analysis failed; details are in the results panel":
        "Analysen misslyckades; detaljer finns i resultatpanelen",
    "Analysis handle":
        "Analys-handle",
    "Analysis handles":
        "Analys-handles",
    "Analysis input does not match the verified source content":
        "Analysens indata stämmer inte med det kontrollerade källinnehållet",
    "Analysis input; independent of visibility":
        "Analysindata; oberoende av synlighet",
    "Analysis layer inputs":
        "Analysens indatalager",
    "Analysis region changed; previous results were cleared.":
        "Analysområdet ändrades; tidigare resultat rensades.",
    "Analysis region changed; the previous region calibration was cleared.":
        "Analysområdet ändrades; det tidigare områdets kalibrering rensades.",
    "Analysis region selected in WCS coordinates":
        "Analysområde valt i WCS-koordinater",
    "Analysis results":
        "Analysresultat",
    "Analysis running in background…":
        "Analysen körs i bakgrunden…",
    "Analysis stopped":
        "Analysen stoppades",
    "Analysis stopped: calibration references conflict or are insufficient":
        "Analysen stoppades: kalibreringsreferenserna motsäger varandra eller räcker inte",
    "Analysis stopped: unit could not be selected safely":
        "Analysen stoppades: enheten kunde inte väljas säkert",
    "Analysis-region clipping for display only; the motor supplied a coordinate, not source line endpoints":
        "Beskärning till analysområdet endast för visning; motorn gav en koordinat, inte källinjernas ändpunkter",
    "Analyze selected region":
        "Analysera valt område",
    "Analyze whole drawing as one floor plan":
        "Analysera hela ritningen som en planritning",
    "Apply calibration":
        "Tillämpa kalibrering",
    "Approximate geometry measurement":
        "Ungefärlig geometrisk mätning",
    "Approximate label evidence":
        "Ungefärligt stöd från etikett",
    "Approximate section-note evidence":
        "Ungefärligt stöd från sektionsanteckning",
    "Aspect ratio":
        "Sidförhållande",
    "Auto (safe)":
        "Auto (säker)",
    "Automatic":
        "Automatisk",
    "Automatic geometry choice; header recognized":
        "Automatiskt geometriskt val; filhuvud igenkänt",
    "Automatic geometry choice; header unavailable":
        "Automatiskt geometriskt val; filhuvud saknas",
    "Automatic geometry-based selection":
        "Automatiskt val utifrån geometri",
    "Automatic layer detection":
        "Automatisk lageridentifiering",
    "Automatic mode stops on unit ambiguity. Explicit units remain identified as user assumptions.":
        "Automatiskt läge stoppar när enheten är tvetydig. Uttryckligen valda enheter förblir märkta som användarens antaganden.",
    "Automatic unit safety stopped the analysis. Review the source and choose an explicit unit only when appropriate; the resulting report will retain the conflict warning. ":
        "Den automatiska enhetskontrollen stoppade analysen. Granska källan och välj en uttrycklig enhet bara när det är lämpligt; rapporten behåller konfliktvarningen. ",
    "Axes":
        "Axlar",
    "Axis finding":
        "Axelsökning",
    "Axis origin":
        "Axlarnas origo",
    "Axis symbol":
        "Axelsymbol",
    "Axis {0}; source label: {1}":
        "Axel {0}; källetikett: {1}",
    "Beam candidate":
        "Balkkandidat",
    "Beam geometry":
        "Balkgeometri",
    "Beam geometry {0:03d}":
        "Balkgeometri {0:03d}",
    "Beam-axis diagnostics":
        "Diagnostik för balkaxlar",
    "Beams":
        "Balkar",
    "Boundary review required":
        "Konturen behöver granskas",
    "CAD drawing could not be opened":
        "CAD-ritningen kunde inte öppnas",
    "CAD drawings (*.dxf *.dwg)":
        "CAD-ritningar (*.dxf *.dwg)",
    "CAD load failed":
        "CAD-inläsningen misslyckades",
    "Calibrate":
        "Kalibrera",
    "Calibrate custom scale…":
        "Kalibrera anpassad skala…",
    "Calibrate drawing scale":
        "Kalibrera ritningens skala",
    "Calibration":
        "Kalibrering",
    "Calibration analysis region must be finite WCS bounds":
        "Kalibreringens analysområde måste ha ändliga WCS-gränser",
    "Calibration applied and saved for this {0}":
        "Kalibreringen tillämpades och sparades för denna {0}",
    "Calibration applied but could not be saved: {0}":
        "Kalibreringen tillämpades men kunde inte sparas: {0}",
    "Calibration applied; source hash unavailable, so it was not saved":
        "Kalibreringen tillämpades; källans hash saknas, så den sparades inte",
    "Calibration belongs to a selected region; clear it or analyse that region":
        "Kalibreringen hör till ett valt område; rensa den eller analysera det området",
    "Calibration consistency tolerance":
        "Tolerans för kalibreringens konsekvens",
    "Calibration history unavailable: {0}":
        "Kalibreringshistoriken är inte tillgänglig: {0}",
    "Calibration invalid: {0}":
        "Ogiltig kalibrering: {0}",
    "Calibration is inconsistent; analysis stopped":
        "Kalibreringen är inkonsekvent; analysen stoppades",
    "Calibration not applied: every reference endpoint must lie inside the selected WCS region.":
        "Kalibreringen tillämpades inte: varje referensändpunkt måste ligga inom det valda WCS-området.",
    "Calibration point selection cancelled":
        "Valet av kalibreringspunkter avbröts",
    "Calibration reference endpoints must lie inside the selected WCS region":
        "Kalibreringsreferensernas ändpunkter måste ligga inom det valda WCS-området",
    "Calibration references":
        "Kalibreringsreferenser",
    "Calibration scope: selected WCS analysis region. Dimensions outside this region remain visible for context and are excluded from bulk proposal actions.":
        "Kalibreringens omfattning: valt WCS-analysområde. Mått utanför området syns som sammanhang men ingår inte i gruppåtgärder.",
    "Calibration status":
        "Kalibreringsstatus",
    "Calibration store contains a non-object record":
        "Kalibreringsarkivet innehåller en post som inte är ett objekt",
    "Calibration store contains a non-object reference":
        "Kalibreringsarkivet innehåller en referens som inte är ett objekt",
    "Calibration store contains an invalid reference: {0}":
        "Kalibreringsarkivet innehåller en ogiltig referens: {0}",
    "Calibration store contains an invalid source record":
        "Kalibreringsarkivet innehåller en ogiltig källpost",
    "Calibration store has an unsupported or invalid format":
        "Kalibreringsarkivet har ett format som inte stöds eller är ogiltigt",
    "Calibration store physical-evidence metadata conflicts":
        "Metadata om fysiska bevis i kalibreringsarkivet motsäger varandra",
    "Calibration store physical-verification flag is invalid":
        "Flaggan för fysisk kontroll i kalibreringsarkivet är ogiltig",
    "Calibration store reference has an unsupported source type":
        "En referens i kalibreringsarkivet har en källtyp som inte stöds",
    "Calibration store reference has invalid WCS coordinates":
        "En referens i kalibreringsarkivet har ogiltiga WCS-koordinater",
    "Calibration store reference has invalid physical distance":
        "En referens i kalibreringsarkivet har ett ogiltigt fysiskt avstånd",
    "Calibration store reference has invalid uncertainty":
        "En referens i kalibreringsarkivet har en ogiltig osäkerhet",
    "Calibration store reference has invalid unit or source provenance":
        "En referens i kalibreringsarkivet har ogiltig enhet eller ursprung",
    "Calibration store reference is missing required fields":
        "En referens i kalibreringsarkivet saknar obligatoriska fält",
    "Calibration was not applied because the selected WCS region changed while the dialog was open.":
        "Kalibreringen tillämpades inte eftersom det valda WCS-området ändrades medan dialogen var öppen.",
    "Cancel active interaction":
        "Avbryt pågående interaktion",
    "Cancel analysis":
        "Avbryt analysen",
    "Cancellation requested; work will stop at the next safe checkpoint and partial results will be discarded":
        "Avbrott begärt; arbetet stoppar vid nästa säkra punkt och delresultat kasseras",
    "Cancelled":
        "Avbruten",
    "Category":
        "Kategori",
    "Class confidence":
        "Klassens tillförlitlighet",
    "Classification categories; not verified physical member counts":
        "Klassificeringskategorier; inte kontrollerade antal fysiska element",
    "Clear active calibration":
        "Rensa aktiv kalibrering",
    "Clear calibration":
        "Rensa kalibrering",
    "Clear the active scale hypothesis and stale analysis; saved calibration history is retained":
        "Rensa den aktiva skalhypotesen och inaktuell analys; kalibreringshistoriken behålls",
    "Closed axis-bubble cycle {0:03d}":
        "Sluten axelbubbelcykel {0:03d}",
    "Closed axis-bubble cycle {0:03d} · {1}":
        "Sluten axelbubbelcykel {0:03d} · {1}",
    "Closed source WCS outline; grid label {0} #{1}":
        "Sluten WCS-kontur i källan; rutnätsetikett {0} nr {1}",
    "Closed source contour; geometric shape candidate only · raw CAD units":
        "Sluten kontur i källan; endast geometrisk formkandidat · CAD-råenheter",
    "Closing after the current read or analysis reaches a safe cancellation checkpoint…":
        "Stänger när pågående inläsning eller analys når en säker avbrottspunkt…",
    "Column candidate":
        "Pelarkandidat",
    "Column-center reference":
        "Referens för pelarcentrum",
    "Columns":
        "Pelare",
    "Controls source drawing visibility only. Analysis input layers are selected above; analysis overlays are controlled separately in the results panel.":
        "Styr bara källritningens synlighet. Analysens indatalager väljs ovan; analysens överlägg styrs i resultatpanelen.",
    "Coordinate reference {0:03d} · provisional label {1}":
        "Koordinatreferens {0:03d} · preliminär etikett {1}",
    "Coordinates":
        "Koordinater",
    "Counters":
        "Räknare",
    "DIMENSION {0}; layer {1}; style {2}; {3}{4}; drawing-derived proposal only":
        "DIMENSION {0}; lager {1}; stil {2}; {3}{4}; endast förslag från ritningen",
    "DIMLFAC={0:g} (effective modelspace factor {1:g})":
        "DIMLFAC={0:g} (effektiv faktor i modellrymden {1:g})",
    "DXF $INSUNITS={0} ({1}); geometric hypothesis: {2}; analysis unit: {3}; geometry and coordinates remain {4}":
        "DXF $INSUNITS={0} ({1}); geometrisk hypotes: {2}; analysenhet: {3}; geometri och koordinater förblir i {4}",
    "DXF definition points; type unsupported":
        "DXF-definitionspunkter; typen stöds inte",
    "DXF drawings (*.dxf)":
        "DXF-ritningar (*.dxf)",
    "DXF file to open":
        "DXF-fil att öppna",
    "DXF type":
        "DXF-typ",
    "Details":
        "Detaljer",
    "Dim source drawing behind results":
        "Dämpa källritningen bakom resultaten",
    "Dimension diagnostics":
        "Måttdiagnostik",
    "Dimension-based scale proposals · inspect every group and conflict":
        "Skalförslag från mått · granska varje grupp och konflikt",
    "Displayed extent":
        "Visad utsträckning",
    "Distinct WCS reference spans":
        "Olika WCS-referensspann",
    "Drag a rectangle to select a region in world coordinates":
        "Dra en rektangel för att välja ett område i världskoordinater",
    "Drawing changed while a read-only working snapshot was being created":
        "Ritningen ändrades medan en skrivskyddad arbetskopia skapades",
    "Drawing changed while it was being loaded; loaded data was discarded":
        "Ritningen ändrades under inläsningen; inlästa data kasserades",
    "Drawing content changed during analysis; the result was discarded":
        "Ritningens innehåll ändrades under analysen; resultatet kasserades",
    "Drawing header and geometry disagree on units":
        "Ritningens filhuvud och geometri är oense om enheterna",
    "Drawing information":
        "Ritningsinformation",
    "Drawing information…":
        "Ritningsinformation…",
    "Drawing point selection is unavailable until a drawing is loaded.":
        "Punktval är inte tillgängligt förrän en ritning har lästs in.",
    "Drawing scale requires unit review":
        "Ritningens skala kräver granskning av enheten",
    "Drawing-derived section dimensions":
        "Sektionsmått från ritningen",
    "ESTIMATE · not source CAD":
        "UPPSKATTNING · inte CAD-geometri från källan",
    "End support evidence":
        "Stöd för ändupplag",
    "Endpoint and segment-midpoint snaps are available near visible geometry. Dimension proposals are drawing-derived hypotheses, not independent physical proof. {0}":
        "Fäst mot ändpunkter och mittpunkter finns nära synlig geometri. Måttförslag är hypoteser från ritningen, inte oberoende fysiska bevis. {0}",
    "Engine layer mapping":
        "Motorns lagermappning",
    "Enter both X and Y coordinates":
        "Ange både X- och Y-koordinat",
    "Enter one or more known physical distances between raw WCS points":
        "Ange ett eller flera kända fysiska avstånd mellan WCS-råpunkter",
    "Enter the source of the independently known physical distance.":
        "Ange källan till det oberoende kända fysiska avståndet.",
    "Error":
        "Fel",
    "Estimate · {0} column centers":
        "Uppskattning · {0} pelarcentrum",
    "Evidence":
        "Belägg",
    "Evidence class":
        "Beläggsklass",
    "Evidence level":
        "Beläggsnivå",
    "Exact geometry measurement":
        "Exakt geometrisk mätning",
    "Explicit analysis layer mapping":
        "Uttrycklig mappning av analyslager",
    "Explicit user attestation only. Drawing dimensions and DIMLFAC proposals cannot qualify.":
        "Endast uttryckligt intygande av användaren. Ritningsmått och DIMLFAC-förslag godtas inte.",
    "Explicitly export unverified column-center references as dashed geometry on the separate AKS_TAHMIN layer":
        "Exportera uttryckligen okontrollerade pelarcentrumreferenser som streckad geometri på det separata lagret AKS_TAHMIN",
    "Exploded LINE/TEXT measurement candidates · review source geometry; not calibration proof":
        "Upplösta LINE/TEXT-mätkandidater · granska källgeometrin; inte kalibreringsbevis",
    "Export analysis DXF":
        "Exportera analys-DXF",
    "Export analysis DXF…":
        "Exportera analys-DXF…",
    "Export failed":
        "Exporten misslyckades",
    "Extent meaning":
        "Utsträckningens betydelse",
    "File":
        "Arkiv",
    "File: {0}\nDXF version: {1}\n$INSUNITS raw header code: {2!r} (metadata only; no unit inference)\n\nModelspace entities: {3:,}\nDisplayed geometry instances: {4:,}\nDisplayed layers: {5}\nLoad: {6:.3f}s parse + {7:.3f}s scene build\nRSS increase / process peak: {8} / {9} MiB\n\n{10}\nDisplayed types: {11}\n\nNot rendered / unsupported counts: {12}\n\nDisplay limitations: curve tessellation is approximate; text glyphs use local system font metrics; entity linetype/lineweight and some annotative/dynamic block behavior are not fully reproduced. This is a read-only review viewport, not a CAD editor or analysis result.":
        "Fil: {0}\nDXF-version: {1}\nRå $INSUNITS-kod i filhuvudet: {2!r} (endast metadata; ingen enhet härleds)\n\nObjekt i modellrymden: {3:,}\nVisade geometriinstanser: {4:,}\nVisade lager: {5}\nInläsning: {6:.3f}s läsning + {7:.3f}s scenbygge\nRSS-ökning / processens topp: {8} / {9} MiB\n\n{10}\nVisade typer: {11}\n\nAntal som inte ritats / inte stöds: {12}\n\nVisningens begränsningar: kurvornas tessellering är ungefärlig; tecken använder systemets typsnitt; objektens linjetyp/linjebredd och visst beteende hos annotativa/dynamiska block återges inte helt. Detta är en skrivskyddad granskningsvy, inte en CAD-redigerare eller ett analysresultat.",
    "Filter layers…":
        "Filtrera lager…",
    "Finding":
        "Iakttagelse",
    "Fit drawing":
        "Anpassa ritningen",
    "Fit drawing (F)":
        "Anpassa ritningen (F)",
    "Floor plans found by their titles (… KALIP PLANI) and the columns above them. Choosing one selects its region; check the frame before analysing.":
        "Planritningar hittade via sina rubriker (… KALIP PLANI) och pelarna ovanför. Att välja en väljer dess område; kontrollera ramen före analysen.",
    "Geometric score={0}; alternatives={1}; alternative geometry={2}; text WCS={3}; text bounds={4}; witness segments={5}; baseline segments={6}; scale intervals={7}; Drawing-internal hypothesis only; independently verify before entering a physical reference.":
        "Geometrisk poäng={0}; alternativ={1}; alternativ geometri={2}; text-WCS={3}; textgränser={4}; vittnessegment={5}; baslinjesegment={6}; skalintervall={7}; Endast hypotes inom ritningen; kontrollera oberoende innan du anger en fysisk referens.",
    "Geometric shape":
        "Geometrisk form",
    "Geometric shape confidence":
        "Den geometriska formens tillförlitlighet",
    "Geometric shape only · physical wall type unverified":
        "Endast geometrisk form · väggens fysiska typ okontrollerad",
    "Geometric unit evidence is conflicting":
        "Geometriska belägg för enheten motsäger varandra",
    "Geometric unit hypothesis":
        "Geometrisk enhetshypotes",
    "Geometry matching scale warning":
        "Skalvarning för geometrisk matchning",
    "Geometry measurement unit":
        "Geometrisk mätenhet",
    "Grid label":
        "Rutnätsetikett",
    "Grid label WCS":
        "Rutnätsetikettens WCS",
    "Grid label handle":
        "Rutnätsetikettens handle",
    "Grid label layer":
        "Rutnätsetikettens lager",
    "Group {0} ({1})":
        "Grupp {0} ({1})",
    "Handle / layer":
        "Handle / lager",
    "Header $INSUNITS={0} ({1}); this does not verify the selected physical unit.":
        "Filhuvud $INSUNITS={0} ({1}); detta kontrollerar inte den valda fysiska enheten.",
    "Header unit":
        "Filhuvudets enhet",
    "Header units are unset/unspecified; calibration remains a user hypothesis.":
        "Filhuvudets enheter är inte angivna; kalibreringen förblir användarens hypotes.",
    "Hide All":
        "Dölj alla",
    "Horizontal":
        "Horisontell",
    "I independently verified this distance from an external physical reference":
        "Jag har kontrollerat detta avstånd oberoende mot en extern fysisk referens",
    "INSERT chain":
        "INSERT-kedja",
    "INSUNITS unset":
        "INSUNITS inte angivet",
    "Information":
        "Information",
    "Initial raw-coordinate view window":
        "Första vyfönster i råkoordinater",
    "Insufficient geometric evidence for selected unit":
        "Otillräckliga geometriska belägg för vald enhet",
    "Known physical distance":
        "Känt fysiskt avstånd",
    "L-shaped contour":
        "L-formad kontur",
    "Label references were inconsistent; scale not used":
        "Etikettreferenserna var inkonsekventa; skalan användes inte",
    "Label rejection diagnostics":
        "Diagnostik för avvisade etiketter",
    "Label scale could not be used: {0}":
        "Etikettskalan kunde inte användas: {0}",
    "Label scale not used; choose a unit or calibrate manually":
        "Etikettskalan användes inte; välj en enhet eller kalibrera manuellt",
    "Layer":
        "Lager",
    "Layers":
        "Lager",
    "Load saved calibration":
        "Läs in sparad kalibrering",
    "Loaded read-only · {0:.2f}s · {1}":
        "Inläst skrivskyddat · {0:.2f}s · {1}",
    "Loaded read-only · {0:.2f}s · {1} unsupported/unrendered entity instances · {2}":
        "Inläst skrivskyddat · {0:.2f}s · {1} objektinstanser som inte stöds/inte ritats · {2}",
    "Loaded saved references for the exact source path and content hash. Review before applying.":
        "Sparade referenser lästes in för exakt samma källsökväg och innehållshash. Granska innan du tillämpar.",
    "Low evidence · not a source axis":
        "Svagt belägg · inte en källaxel",
    "Low-evidence references":
        "Referenser med svagt belägg",
    "MINSERT placement":
        "MINSERT-placering",
    "Measurement confidence":
        "Mätningens tillförlitlighet",
    "Measurement unit basis":
        "Mätenhetens grund",
    "Multi-column axis estimates":
        "Axeluppskattningar med flera pelare",
    "Multiple DIMENSION scale groups occur inside this region; select a spatially coherent subregion or choose references individually.":
        "Det finns flera DIMENSION-skalgrupper i området; välj ett rumsligt sammanhängande delområde eller välj referenserna en och en.",
    "Multiple numerical scale groups lie in this region. Select a spatially coherent subregion or choose proposals individually.":
        "Det finns flera numeriska skalgrupper i området. Välj ett rumsligt sammanhängande delområde eller förslagen en och en.",
    "Next: choose the unit, then Analysis → Select analysis region around one floor plan and Analyze selected region (or Analyze whole drawing if the file is a single plan)":
        "Nästa steg: välj enhet, sedan Analys → Välj analysområde runt en planritning och Analysera valt område (eller Analysera hela ritningen om filen bara har en plan)",
    "No analysis result":
        "Inget analysresultat",
    "No calibration references entered":
        "Inga kalibreringsreferenser angivna",
    "No calibration references entered. {0}":
        "Inga kalibreringsreferenser angivna. {0}",
    "No drawing":
        "Ingen ritning",
    "No multi-geometry scale group.":
        "Ingen skalgrupp med flera geometrier.",
    "No result":
        "Inget resultat",
    "No result yet":
        "Inget resultat ännu",
    "No successful analysis result is available to export":
        "Det finns inget lyckat analysresultat att exportera",
    "No usable DIMENSION reference lies in this region. Use a known local WCS span instead.":
        "Det finns ingen användbar DIMENSION-referens i området. Använd i stället ett känt lokalt WCS-spann.",
    "No usable DIMENSION reference lies inside the selected region; use a known local WCS span instead.":
        "Det finns ingen användbar DIMENSION-referens i det valda området; använd i stället ett känt lokalt WCS-spann.",
    "No usable dimension-based scale group was found.":
        "Ingen användbar skalgrupp från mått hittades.",
    "No usable dimension-derived scale proposal was found.":
        "Inget användbart skalförslag från mått hittades.",
    "None recorded":
        "Inget registrerat",
    "Not checked":
        "Inte kontrollerat",
    "Not selected":
        "Inte valt",
    "Not stated":
        "Inte angivet",
    "Objects":
        "Objekt",
    "One reference; not cross-checked and not physically verified.":
        "En referens; inte korskontrollerad och inte fysiskt kontrollerad.",
    "Only DXF and DWG drawings are supported":
        "Endast DXF- och DWG-ritningar stöds",
    "Open CAD drawing":
        "Öppna CAD-ritning",
    "Open DXF (Ctrl+O)":
        "Öppna DXF (Ctrl+O)",
    "Open DXF / DWG…":
        "Öppna DXF / DWG…",
    "Open a DXF or DWG before analysis":
        "Öppna en DXF eller DWG före analysen",
    "Open a drawing before calibrating its scale":
        "Öppna en ritning innan du kalibrerar dess skala",
    "Original WCS region":
        "Ursprungligt WCS-område",
    "Original message":
        "Ursprungligt meddelande",
    "Owner-reviewed project measurements support drawing-derived section dimensions. Independent physical verification and physical prescreens remain separate.":
        "Projektmått som ägaren granskat stöder sektionsmåtten från ritningen. Oberoende fysisk kontroll och fysiska förgranskningar hålls åtskilda.",
    "Paired line geometry":
        "Parad linjegeometri",
    "Paired source LINE handles":
        "Handles för parade LINE i källan",
    "Parent INSERT handle":
        "Överordnad INSERT-handle",
    "Physical beam verified":
        "Fysisk balk kontrollerad",
    "Physical dimensions":
        "Fysiska mått",
    "Physical distance":
        "Fysiskt avstånd",
    "Physical prescreen reason":
        "Orsak till fysisk förgranskning",
    "Physical prescreen status":
        "Status för fysisk förgranskning",
    "Physical scale confidence":
        "Den fysiska skalans tillförlitlighet",
    "Physical section dimensions (scale hypothesis)":
        "Fysiska sektionsmått (skalhypotes)",
    "Physical type":
        "Fysisk typ",
    "Pick WCS point {0} in the viewport; ESC cancels point selection.":
        "Välj WCS-punkt {0} i vyn; ESC avbryter punktvalet.",
    "Pick point {0} on drawing…":
        "Välj punkt {0} på ritningen…",
    "Pick point {0}; endpoint/midpoint snaps are active. ESC cancels.":
        "Välj punkt {0}; fäst mot ändpunkt/mittpunkt är aktivt. ESC avbryter.",
    "Placement ID":
        "Placerings-ID",
    "Placement column":
        "Placeringskolumn",
    "Placement row":
        "Placeringsrad",
    "Point selection cancelled; calibration references were unchanged.":
        "Punktvalet avbröts; kalibreringsreferenserna ändrades inte.",
    "Point {0}":
        "Punkt {0}",
    "Pre-screen: {0}":
        "Förgranskning: {0}",
    "Properties":
        "Egenskaper",
    "Property":
        "Egenskap",
    "Proximity candidate only":
        "Endast närhetskandidat",
    "Quit":
        "Avsluta",
    "Raw WCS axis endpoints":
        "WCS-axelns råa ändpunkter",
    "Raw corners WCS":
        "Råa hörn i WCS",
    "Raw dimensions":
        "Råa mått",
    "Raw section dimensions":
        "Råa sektionsmått",
    "Raw span":
        "Rått spann",
    "Raw units per physical unit":
        "Råenheter per fysisk enhet",
    "Raw world coordinate in the source drawing":
        "Rå världskoordinat i källritningen",
    "Raw → candidate":
        "Rå → kandidat",
    "Re-running with label scale {0}, column layer {1}…":
        "Kör om med etikettskala {0}, pelarlager {1}…",
    "Read-only desktop DXF viewer prototype":
        "Prototyp av skrivskyddad DXF-visare för skrivbordet",
    "Reading CAD drawing…":
        "Läser CAD-ritningen…",
    "Reason":
        "Orsak",
    "Reason code / text":
        "Orsakskod / text",
    "Rectangular contour":
        "Rektangulär kontur",
    "Reference not added: {0}":
        "Referensen lades inte till: {0}",
    "Reference source":
        "Referenskälla",
    "Reference {0}":
        "Referens {0}",
    "Region":
        "Område",
    "Region selection is too small":
        "Det valda området är för litet",
    "Region set to '{0}'. Check the orange frame, then Analyze selected region.":
        "Området satt till ”{0}”. Kontrollera den orange ramen och välj sedan Analysera valt område.",
    "Region: not selected":
        "Område: inte valt",
    "Region: whole drawing (single floor plan)":
        "Område: hela ritningen (en planritning)",
    "Regulatory status":
        "Regelstatus",
    "Remove selected":
        "Ta bort markerade",
    "Result":
        "Resultat",
    "Review status":
        "Granskningsstatus",
    "Run the existing analysis engine without blocking the interface":
        "Kör analysmotorn utan att låsa gränssnittet",
    "Running existing engine…":
        "Motorn körs…",
    "SOURCE CAD geometry":
        "KÄLLANS CAD-geometri",
    "Saved calibration record is invalid: {0}":
        "Den sparade kalibreringsposten är ogiltig: {0}",
    "Saved references loaded for the exact source path and hash; {0}. Review before applying.":
        "Sparade referenser lästes in för exakt samma källsökväg och hash; {0}. Granska innan du tillämpar.",
    "Scale evidence level":
        "Beläggsnivå för skalan",
    "Scale found in column labels":
        "Skala hittad i pelaretiketterna",
    "Scale group":
        "Skalgrupp",
    "Scale groups":
        "Skalgrupper",
    "Scale hypotheses (raw/cm)":
        "Skalhypoteser (rå/cm)",
    "Scale source":
        "Skalans källa",
    "Scope is determined only from DIMENSION WCS definition points and the selected analysis rectangle.":
        "Omfattningen bestäms bara av DIMENSION-objektens WCS-definitionspunkter och den valda analysrektangeln.",
    "Scope note: {0} DIMENSION object(s) occur in block definitions and are not included in modelspace scale proposals.":
        "Om omfattningen: {0} DIMENSION-objekt finns i blockdefinitioner och ingår inte i modellrymdens skalförslag.",
    "Section note evidence":
        "Belägg från sektionsanteckning",
    "Section note within notation precision; unresolved":
        "Sektionsanteckning inom skrivprecisionen; olöst",
    "Select a rectangular analysis region first, or use Analysis → Analyze whole drawing as one floor plan":
        "Välj först ett rektangulärt analysområde, eller använd Analys → Analysera hela ritningen som en planritning",
    "Select analysis region (drag rectangle)":
        "Välj analysområde (dra en rektangel)",
    "Select analysis region…":
        "Välj analysområde…",
    "Select or enter both WCS points A and B before adding this reference.":
        "Välj eller ange båda WCS-punkterna A och B innan du lägger till referensen.",
    "Select the source layer used by the {0} analysis. This is independent of source-layer visibility.":
        "Välj källagret som analysen ”{0}” använder. Det är oberoende av källagrens synlighet.",
    "Selected analysis unit":
        "Vald analysenhet",
    "Selected source text · handle {0}":
        "Vald källtext · handle {0}",
    "Selected unit conflicts with drawing header":
        "Den valda enheten motsäger ritningens filhuvud",
    "Selected unit differs from geometric hypothesis":
        "Den valda enheten skiljer sig från den geometriska hypotesen",
    "Selected {0} · source handle {1}":
        "Vald {0} · källans handle {1}",
    "Selection source":
        "Urvalets källa",
    "Separate output required":
        "Separat utdata krävs",
    "Severity":
        "Allvarlighetsgrad",
    "Show All":
        "Visa alla",
    "Show or hide {0} analysis overlays; source drawing layers are controlled separately":
        "Visa eller dölj analysöverlägg ”{0}”; källritningens lager styrs separat",
    "Show source drawing":
        "Visa källritningen",
    "Show/hide layer {0}":
        "Visa/dölj lager {0}",
    "Some geometry was excluded by region policy":
        "En del geometri uteslöts av områdesregeln",
    "Source / provenance":
        "Källa / ursprung",
    "Source A={0}; B={1}; calibration A={2}; B={3}; DIMENSION measurement={4}; DIMTYPE={5}; coordinate basis={6}; DIMLFAC raw={7}; effective={8}; raw override={9!r}":
        "Källa A={0}; B={1}; kalibrering A={2}; B={3}; DIMENSION-mått={4}; DIMTYPE={5}; koordinatgrund={6}; DIMLFAC rå={7}; effektiv={8}; rå ersättning={9!r}",
    "Source WCS outline vertices":
        "Hörn i källans WCS-kontur",
    "Source axes":
        "Källaxlar",
    "Source axis":
        "Källaxel",
    "Source axis {0:03d} · {1}":
        "Källaxel {0:03d} · {1}",
    "Source closed-cycle topology":
        "Topologi för sluten cykel i källan",
    "Source cycle handles":
        "Handles för källcykeln",
    "Source drawing changed after it was loaded; reload before analysis":
        "Källritningen ändrades efter inläsningen; läs in den igen före analysen",
    "Source drawing label matched":
        "Etikett i källritningen matchad",
    "Source drawing remains read-only; generated DXF output is temporary":
        "Källritningen förblir skrivskyddad; skapad DXF är tillfällig",
    "Source drawing semantic candidate":
        "Elementkandidat i källritningen",
    "Source entity INSERT contexts":
        "INSERT-sammanhang för källobjektet",
    "Source entity type":
        "Källobjektets typ",
    "Source geometry supports conflicting standard unit hypotheses. The selected unit remains an analysis assumption, not a verified physical scale.":
        "Källgeometrin stöder motstridiga standardhypoteser om enheten. Den valda enheten förblir ett analysantagande, inte en kontrollerad fysisk skala.",
    "Source geometry type":
        "Källgeometrins typ",
    "Source geometry {0}{1}; dimensions {2} raw drawing units; {3}":
        "Källgeometri {0}{1}; mått {2} råa ritningsenheter; {3}",
    "Source handle":
        "Källans handle",
    "Source handle unresolved":
        "Källans handle olöst",
    "Source handles":
        "Källans handles",
    "Source handles unavailable":
        "Källans handles saknas",
    "Source label handle":
        "Källetikettens handle",
    "Source label layer":
        "Källetikettens lager",
    "Source label text":
        "Källetikettens text",
    "Source layer visibility is independent":
        "Källagrens synlighet är oberoende",
    "Source layers":
        "Källager",
    "Source of the known physical distance":
        "Källa till det kända fysiska avståndet",
    "Source relation resolved":
        "Källrelation löst",
    "Source relations":
        "Källrelationer",
    "Source semantic evidence":
        "Betydelsebelägg i källan",
    "Source symbol topology · excluded from beam results":
        "Symboltopologi i källan · utesluten från balkresultaten",
    "Source topology review":
        "Granskning av källans topologi",
    "Source topology · excluded from beam candidates":
        "Källans topologi · utesluten från balkkandidaterna",
    "Source-axis geometry diagnostics":
        "Geometridiagnostik för källaxlar",
    "Status":
        "Status",
    "Structural CAD Analyzer — {0}":
        "Structural CAD Analyzer — {0}",
    "Summary":
        "Sammanfattning",
    "Supporting source handles":
        "Stödjande källhandles",
    "T-shaped contour":
        "T-formad kontur",
    "Technical axis candidate":
        "Teknisk axelkandidat",
    "Technical axis record":
        "Teknisk axelpost",
    "Technical class":
        "Teknisk klass",
    "Technical finding code":
        "Teknisk iakttagelsekod",
    "Technical geometry status":
        "Teknisk geometristatus",
    "Technical region policy":
        "Teknisk områdesregel",
    "Technical shape code":
        "Teknisk formkod",
    "Technical source-label status":
        "Teknisk status för källetiketten",
    "Text handle / value":
        "Texthandle / värde",
    "The active calibration changed; previous analysis results were cleared.":
        "Den aktiva kalibreringen ändrades; tidigare analysresultat rensades.",
    "The current engine stage completed; no partial result was accepted.":
        "Motorns aktuella steg är klart; inget delresultat godtogs.",
    "The header and geometry-based unit hypothesis disagree. Physical units remain unresolved.":
        "Filhuvudet och den geometriska enhetshypotesen är oense. De fysiska enheterna förblir olösta.",
    "The original source entity could not be resolved with sufficient confidence.":
        "Det ursprungliga källobjektet kunde inte bestämmas med tillräcklig säkerhet.",
    "The selected analysis unit conflicts with the DXF header. The selected unit was retained; physical units remain unverified.":
        "Den valda analysenheten motsäger DXF-filhuvudet. Den valda enheten behölls; de fysiska enheterna förblir okontrollerade.",
    "The selected unit differs from the geometry-based hypothesis. No automatic unit override was applied.":
        "Den valda enheten skiljer sig från den geometriska hypotesen. Ingen automatisk enhetsändring gjordes.",
    "The source drawing cannot be used as the analysis output target.":
        "Källritningen kan inte användas som mål för analysens utdata.",
    "The unit could not be determined automatically, but {0} column labels agree with the drawn shapes at one standard scale:\n\n    Scale: {1}  ({2:g} cm per drawing unit)\n    Column layer: {3}\n    Labels read: {4}\n\nCheck the title block (e.g. 1/50). If it matches, the analysis will use this scale as a calibration. It is read from the drawing, not physically verified; the report keeps that warning.\n\nAnalyse with this scale?":
        "Enheten kunde inte bestämmas automatiskt, men {0} pelaretiketter stämmer med de ritade formerna i en standardskala:\n\n    Skala: {1}  ({2:g} cm per ritningsenhet)\n    Pelarlager: {3}\n    Lästa etiketter: {4}\n\nKontrollera namnrutan (t.ex. 1/50). Om den stämmer används skalan som kalibrering i analysen. Den är läst ur ritningen, inte fysiskt kontrollerad; rapporten behåller den varningen.\n\nAnalysera med denna skala?",
    "There is not enough independent geometry to validate the selected unit. Physical dimensions remain unverified.":
        "Det finns inte tillräckligt med oberoende geometri för att bekräfta den valda enheten. De fysiska måtten förblir okontrollerade.",
    "These are drawing-derived hypotheses, grouped by overlapping display-rounding intervals and distinct source handles; repeated graphics are not independent proof. ":
        "Detta är hypoteser från ritningen, grupperade efter överlappande avrundningsintervall i visningen och olika källhandles; upprepad grafik är inget oberoende bevis. ",
    "This file holds {0} floor plans: pick one in the Plan list of the Analysis toolbar (analysing the whole file as one plan is meaningless)":
        "Filen innehåller {0} planritningar: välj en i listan Plan i verktygsfältet Analys (att analysera hela filen som en plan är meningslöst)",
    'This file holds one floor plan beside other titled drawings (sections, details, tables): pick it in the Plan list of the Analysis toolbar so that only the plan is analysed':
        'Filen innehåller en planritning bredvid andra ritningar med rubrik (sektioner, detaljer, tabeller): välj den i listan Plan i verktygsfältet Analys så att bara planen analyseras',
    "This vertical geometry is an analysis candidate; its physical structural type is unresolved.":
        "Denna vertikala geometri är en analyskandidat; dess fysiska bärande typ är olöst.",
    "Topology evidence":
        "Topologiskt belägg",
    "U-shaped contour":
        "U-formad kontur",
    "UNIT AMBIGUOUS · automatic unit selection stopped":
        "ENHET TVETYDIG · automatiskt enhetsval stoppat",
    "UNIT AMBIGUOUS — automatic analysis stopped; no unit was inferred":
        "ENHET TVETYDIG — automatisk analys stoppad; ingen enhet härleddes",
    "UNIT UNVERIFIED · DXF $INSUNITS={0} ({1}); header metadata does not verify physical units":
        "ENHET OKONTROLLERAD · DXF $INSUNITS={0} ({1}); filhuvudets metadata kontrollerar inte fysiska enheter",
    "UNIT: CALIBRATION INCONSISTENT — analysis stopped":
        "ENHET: KALIBRERING INKONSEKVENT — analysen stoppad",
    "UNIT: not analyzed":
        "ENHET: inte analyserad",
    "Uncertain":
        "Osäker",
    "Uncertainty":
        "Osäkerhet",
    "Unclassified source-axis geometry":
        "Oklassificerad källaxelgeometri",
    "Unit":
        "Enhet",
    "Unit confidence":
        "Enhetens tillförlitlighet",
    "Unit confidence details":
        "Detaljer om enhetens tillförlitlighet",
    "Unit safety":
        "Enhetskontroll",
    "Unit selection and DXF header conflict remain visible here":
        "Enhetsvalet och konflikten med DXF-filhuvudet syns här",
    "Unit status code":
        "Enhetens statuskod",
    "Unit status unavailable — analysis failed":
        "Enhetsstatus saknas — analysen misslyckades",
    "Unit status: not analyzed":
        "Enhetsstatus: inte analyserad",
    "Unresolved":
        "Olöst",
    "Use when the file contains a single floor plan only (no sections or details); no region selection needed":
        "Använd bara när filen innehåller en enda planritning (inga sektioner eller detaljer); inget områdesval behövs",
    "User-selected unit":
        "Enhet vald av användaren",
    "User-selected unit agrees with header":
        "Användarens enhet stämmer med filhuvudet",
    "User-selected unit conflicts with header":
        "Användarens enhet motsäger filhuvudet",
    "User-selected unit conflicts with header and geometry hypothesis":
        "Användarens enhet motsäger filhuvudet och den geometriska hypotesen",
    "User-selected unit; header unit unknown":
        "Enhet vald av användaren; filhuvudets enhet okänd",
    "User-supplied calibration is an explicit scale hypothesis. WCS coordinates and geometry remain raw; INSUNITS conflicts and physical-check restrictions remain active. Physical evidence is user-attested, not software-audited.":
        "Användarens kalibrering är en uttrycklig skalhypotes. WCS-koordinater och geometri förblir råa; INSUNITS-konflikter och begränsningar för fysisk kontroll gäller fortfarande. Fysiska bevis intygas av användaren, inte granskade av programmet.",
    "Vertical":
        "Vertikal",
    "Vertical candidate {0:03d} · {1}":
        "Vertikal kandidat {0:03d} · {1}",
    "Vertical classes: columns {0}":
        "Vertikala klasser: pelare {0}",
    "Vertical geometry":
        "Vertikal geometri",
    "Vertical geometry paths: {0} column-path records + {1} dedicated-wall-path records; {2} unique vertical geometries. Beam pairs {3} geometric + {4} uncertain; Axis motor separately: {5} vertical / {6} horizontal ({7})":
        "Vägar för vertikal geometri: {0} poster via pelarvägen + {1} via väggvägen; {2} unika vertikala geometrier. Balkpar {3} geometriska + {4} osäkra; axelmotorn separat: {5} vertikala / {6} horisontella ({7})",
    "Vertical-element class requires review":
        "Det vertikala elementets klass behöver granskas",
    "View":
        "Visa",
    "View tools":
        "Visningsverktyg",
    "WCS aligned definition points":
        "Justerade WCS-definitionspunkter",
    "WCS closed outline; paired source LINEs {0}; grid-label TEXT #{1}; not classified as a beam":
        "Sluten WCS-kontur; parade LINE i källan {0}; TEXT för rutnätsetikett nr {1}; inte klassad som balk",
    "WCS coordinate {0}; source geometry":
        "WCS-koordinat {0}; källgeometri",
    "WCS coordinate {0}; supporting columns {1}; support spread {2}":
        "WCS-koordinat {0}; stödjande pelare {1}; stödets spridning {2}",
    "WCS coordinates; raw drawing units":
        "WCS-koordinater; råa ritningsenheter",
    "WCS point {0}":
        "WCS-punkt {0}",
    "WCS region: {0:.3f}, {1:.3f} — {2:.3f}, {3:.3f}":
        "WCS-område: {0:.3f}, {1:.3f} — {2:.3f}, {3:.3f}",
    "WCS span":
        "WCS-spann",
    "WCS witness points projected along OCS dimension direction":
        "WCS-vittnespunkter projicerade längs OCS-måttriktningen",
    "Wait for or cancel the current analysis before changing the region.":
        "Vänta tills den pågående analysen är klar eller avbryt den innan du ändrar området.",
    "Wait for or cancel the running analysis before clearing calibration.":
        "Vänta tills den pågående analysen är klar eller avbryt den innan du rensar kalibreringen.",
    "Wait for the current analysis to finish before opening another drawing":
        "Vänta tills den pågående analysen är klar innan du öppnar en annan ritning",
    "Wall candidates":
        "Väggkandidater",
    "Wall shape {0:03d} · {1}":
        "Väggform {0:03d} · {1}",
    "Wall-shape candidate":
        "Väggformskandidat",
    "Wall-type candidate":
        "Väggtypskandidat",
    "Walls":
        "Väggar",
    "Warning":
        "Varning",
    "Whole drawing = one plan":
        "Hela ritningen = en plan",
    "Witness + baseline handles":
        "Vittnes- + baslinjehandles",
    "Write estimated axes to DXF (AKS_TAHMIN)":
        "Skriv uppskattade axlar till DXF (AKS_TAHMIN)",
    "X {0:,.3f}   Y {1:,.3f}   (raw drawing units)":
        "X {0:,.3f}   Y {1:,.3f}   (råa ritningsenheter)",
    "X —   Y —   (raw drawing units)":
        "X —   Y —   (råa ritningsenheter)",
    "Zoom in":
        "Zooma in",
    "Zoom in (+)":
        "Zooma in (+)",
    "Zoom out":
        "Zooma ut",
    "Zoom out (−)":
        "Zooma ut (−)",
    "bbox {0}, {1} — {2}, {3} raw units":
        "bbox {0}; {1} — {2}; {3} råenheter",
    "boundary review {0}":
        "konturgranskning {0}",
    "display text unavailable":
        "visningstext saknas",
    "free WCS point · no snap within 14 screen pixels":
        "fri WCS-punkt · ingen fästpunkt inom 14 pixlar",
    "no detail heading":
        "ingen detaljrubrik",
    "non-finite WCS definition point":
        "icke ändlig WCS-definitionspunkt",
    "non-finite dimension measurement or projected point":
        "icke ändligt måttvärde eller projicerad punkt",
    "non-positive or non-finite dimension data":
        "måttdata noll, negativa eller icke ändliga",
    "original definition points retained":
        "ursprungliga definitionspunkter behålls",
    "owner-reviewed drawing scale":
        "ritningsskala granskad av ägaren",
    "section note {0} #{1}":
        "sektionsanteckning {0} nr {1}",
    "selected region and exact source hash":
        "valt område och exakt källhash",
    "unrepresentable dimension scale proposal":
        "skalförslag från mått som inte kan representeras",
    "unverified scale hypothesis":
        "okontrollerad skalhypotes",
    "user-attested external references":
        "externa referenser intygade av användaren",
    "virtual/no handle":
        "virtuell/utan handle",
    "wall candidates {0}":
        "väggkandidater {0}",
    "whole drawing and exact source hash":
        "hela ritningen och exakt källhash",
    "zero DIMLFAC cannot produce a usable length proposal":
        "DIMLFAC noll kan inte ge en användbar längd",
    "{0} dimension-derived scale group(s) are listed; none is applied.":
        "{0} skalgrupper från mått listas; ingen tillämpas.",
    "{0} distinct WCS spans; numerical consistency only, not physical verification.":
        "{0} olika WCS-spann; endast numerisk konsekvens, ingen fysisk kontroll.",
    "{0} distinct references are user-attested as externally verified. The software has not independently audited those sources.":
        "{0} olika referenser är intygade av användaren som externt kontrollerade. Programmet har inte granskat dessa källor.",
    "{0} errors, {1} warnings, {2} notes. Counts are geometric candidates, not verified members.":
        "{0} fel, {1} varningar, {2} anteckningar. Antalen är geometriska kandidater, inte kontrollerade element.",
    "{0} multi-geometry groups; largest: {1}":
        "{0} grupper med flera geometrier; största: {1}",
    "{0} paired beams ({1} with a source label)":
        "{0} parade balkar ({1} med källetikett)",
    "{0} plans found — choose…":
        "{0} planer hittade — välj…",
    "{0} to review":
        "{0} att granska",
    "{0} vertical elements: ":
        "{0} vertikala element: ",
    "{0} wall candidates":
        "{0} väggkandidater",
    "{0} {1}: {2} independent source geometry / {3} labels":
        "{0} {1}: {2} oberoende källgeometrier / {3} etiketter",
    "{0} · source label {1} · physical member unverified":
        "{0} · källetikett {1} · fysiskt element okontrollerat",
    "{0}: 1 {1} = {2:.12g} raw CAD units. Raw WCS geometry is unchanged. {3}":
        "{0}: 1 {1} = {2:.12g} CAD-råenheter. Rå WCS-geometri ändras inte. {3}",
    "{0}: conflicting or insufficient references. Analysis will not run.":
        "{0}: motstridiga eller otillräckliga referenser. Analysen körs inte.",
    "Language / Dil":
        "Språk / Dil",
    "Wait for the current reading or analysis to finish before changing the language.":
        "Vänta tills pågående inläsning eller analys är klar innan du byter språk.",
    "Interface language for this run (tr, en, de, fr, it, es or sv); read at start-up":
        "Gränssnittets språk för denna körning (tr, en, de, fr, it, es eller sv); läses vid start",
    "Use":
        "Använd",
    "On":
        "På",
    "{0} columns":
        "{0} pelare",
    "UNIT: CUSTOM {0} · {1:.8g} raw/unit":
        "ENHET: ANPASSAD {0} · {1:.8g} rå/enhet",
    "UNIT: CUSTOM {0} · {1:.8g} raw/unit · {2}":
        "ENHET: ANPASSAD {0} · {1:.8g} rå/enhet · {2}",
    "{0} · {1} · {2:,} displayed{3}":
        "{0} · {1} · {2:,} visade{3}",
    "UNIT: {0} · {1} · {2}":
        "ENHET: {0} · {1} · {2}",
    "none":
        "ingen",
    "unavailable":
        "saknas",
    "unresolved":
        "olöst",
    "Displayed category":
        "Visad kategori",
    "Displayed result":
        "Visat resultat",
    "Displayed evidence":
        "Visat belägg",
    "Source handle(s)":
        "Källans handle(s)",
    "Display details":
        "Visningsdetaljer",
    "Please upload only the reinforced-concrete formwork plan of a single floor. Uploading architectural plans, sections, rebar details or mixed sheets may lead to incorrect analysis results.\n\nPrepare the plan in AutoCAD as a separate DWG/DXF file (WBLOCK). Then open it: File → Open DXF / DWG… (Ctrl+O), a recent file, or drag a .dxf / .dwg file here.":
        "Ladda endast upp formritningen i armerad betong för ett enda våningsplan. Att ladda upp arkitektritningar, sektioner, armeringsdetaljer eller blandade blad kan ge felaktiga analysresultat.\n\nFörbered ritningen i AutoCAD som en separat DWG/DXF-fil (WBLOCK). Öppna den sedan: Arkiv → Öppna DXF / DWG… (Ctrl+O), en senaste fil, eller dra en .dxf- / .dwg-fil hit.",
    "Recent files":
        "Senaste filer",
    "Export element list (CSV)…":
        "Exportera elementlista (CSV)…",
    "Columns, walls and beams with labels, sizes and classes, for a spreadsheet":
        "Pelare, väggar och balkar med etiketter, mått och klasser, för ett kalkylblad",
    "CSV tables (*.csv)":
        "CSV-tabeller (*.csv)",
    "{0} elements written to {1}":
        "{0} element skrivna till {1}",
    "Search results: label, class, handle… (Ctrl+F)":
        "Sök i resultaten: etikett, klass, handle… (Ctrl+F)",
    "Search results":
        "Sök i resultaten",
    "Help":
        "Hjälp",
    "User guide…":
        "Användarhandbok…",
    "User guide":
        "Användarhandbok",
    "Close":
        "Stäng",
    "◀ Previous uncertain":
        "◀ Föregående osäker",
    "Next uncertain ▶":
        "Nästa osäker ▶",
    "Go to the previous uncertain item (Shift+F3)":
        "Gå till föregående osäkra post (Shift+F3)",
    "Go to the next uncertain item (F3)":
        "Gå till nästa osäkra post (F3)",
    "Next uncertain item":
        "Nästa osäkra post",
    "Previous uncertain item":
        "Föregående osäkra post",
    "No uncertain items in the results":
        "Inga osäkra poster i resultaten",
    "Uncertain item {0} of {1}":
        "Osäker post {0} av {1}",
    "{0} s":
        "{0} s",
    "{0} min {1} s":
        "{0} min {1} s",
    "{0} · {1} · {2}":
        "{0} · {1} · {2}",
    "{0} {1}":
        "{0} {1}",
    "reading the drawing":
        "ritningen läses",
    "columns":
        "pelare",
    "walls":
        "väggar",
    "beams":
        "balkar",
    "classifying columns and walls":
        "pelare och väggar klassificeras",
    "axes":
        "axlar",
    "writing the result":
        "resultatet skrivs",
    "Check":
        "Kontroll",
    "You marked this result as correct":
        "Du markerade resultatet som rätt",
    "You marked this result as wrong":
        "Du markerade resultatet som fel",
    "Not checked yet: right-click, or Ctrl+1 correct / Ctrl+2 wrong":
        "Inte kontrollerat än: högerklicka, eller Ctrl+1 rätt / Ctrl+2 fel",
    "Select a result row first":
        "Välj först en resultatrad",
    "This row has no source handle; it cannot be marked":
        "Raden har inget källhandle; den kan inte markeras",
    "The check could not be saved: {0}":
        "Kontrollen kunde inte sparas: {0}",
    "Checked results in this drawing: {0} correct, {1} wrong":
        "Kontrollerade resultat i ritningen: {0} rätt, {1} fel",
    "Mark as correct (Ctrl+1)":
        "Markera som rätt (Ctrl+1)",
    "Mark as wrong (Ctrl+2)":
        "Markera som fel (Ctrl+2)",
    "Clear check mark (Ctrl+0)":
        "Ta bort kontrollmarkering (Ctrl+0)",
    "Mark result as correct":
        "Markera resultatet som rätt",
    "Mark result as wrong":
        "Markera resultatet som fel",
    "Clear check mark":
        "Ta bort kontrollmarkering",
    "Open error log folder":
        "Öppna mappen med fellogg",
    "The error log folder could not be created: {0}":
        "Mappen för felloggen kunde inte skapas: {0}",
    "Could not open error log folder":
        "Det gick inte att öppna felloggsmappen",
    "The system file manager did not open this folder:\n{0}\n\nUse Copy path to open it manually.":
        "Filhanteraren öppnade inte den här mappen:\n{0}\n\nAnvänd Kopiera sökväg för att öppna den manuellt.",
    "Copy path":
        "Kopiera sökväg",
    "Export check marks (JSON)…":
        "Exportera kontrollmarkeringar (JSON)…",
    "Your correct/wrong marks for this drawing, without file names, as ground truth":
        "Dina rätt/fel-markeringar för ritningen, utan filnamn, som facit (ground truth)",
    "No check marks for this drawing yet":
        "Inga kontrollmarkeringar för ritningen än",
    "JSON files (*.json)":
        "JSON-filer (*.json)",
    "{0} check marks written to {1}":
        "{0} kontrollmarkeringar skrivna till {1}",
    "Quick start…":
        "Snabbstart…",
    "Quick start":
        "Snabbstart",
    "Keyboard and mouse…":
        "Tangentbord och mus…",
    "Keyboard and mouse":
        "Tangentbord och mus",
    "1. Open a DXF or DWG (Ctrl+O, Recent files, or drag it onto the window). The source is never changed.\n2. A file with a single plan can use Whole drawing = one plan. If the sheet holds several floor plans, pick one in the Plan list; otherwise use 1 · Select region and drag a rectangle around one floor plan.\n3. Press 2 · Analyze region. If the unit is unclear (e.g. a 1/50 sheet drawn in paper metres), the program offers the scale it reads from the column labels; accept it only if it matches the title block.\n4. Read the Summary row first. Double-click a result row to zoom to it; Ctrl+F searches the results.\n5. File → Export element list (CSV) gives a spreadsheet; Export analysis DXF gives the marked drawing.\n\nEvery class is a candidate found from geometry and labels; an engineer checks it before use.":
        "1. Öppna en DXF eller DWG (Ctrl+O, Senaste filer, eller dra den till fönstret). Källan ändras aldrig.\n2. En fil med en enda plan kan använda Hela ritningen = en plan. Om ritningsbladet har flera planritningar, välj en i listan Plan; annars använd 1 · Välj område och dra en rektangel runt en planritning.\n3. Tryck på 2 · Analysera område. Om enheten är oklar (t.ex. ett 1/50-blad ritat i pappersmeter) föreslår programmet skalan det läser ur pelaretiketterna; godta den bara om den stämmer med namnrutan.\n4. Läs först raden Sammanfattning. Dubbelklicka på en resultatrad för att zooma dit; Ctrl+F söker i resultaten.\n5. Arkiv → Exportera elementlista (CSV) ger ett kalkylblad; Exportera analys-DXF ger den markerade ritningen.\n\nVarje klass är en kandidat hittad ur geometri och etiketter; en ingenjör kontrollerar den före användning.",
    "Ctrl+O  open drawing\nF  fit drawing\n+ / −  zoom\nMouse wheel  zoom at the pointer\nMiddle button drag  pan\nEsc  cancel the current interaction\nCtrl+F  search results\nDouble-click a result  zoom to the element\nF3 / Shift+F3  next / previous uncertain item\nCtrl+1 / Ctrl+2 / Ctrl+0  mark the result correct / wrong, clear the mark\nF1  user guide\nCtrl+Q  quit":
        "Ctrl+O  öppna ritning\nF  anpassa ritningen\n+ / −  zooma\nMushjul  zooma vid pekaren\nDra med mittknappen  panorera\nEsc  avbryt pågående interaktion\nCtrl+F  sök i resultaten\nDubbelklicka på ett resultat  zooma till elementet\nF3 / Shift+F3  nästa / föregående osäkra post\nCtrl+1 / Ctrl+2 / Ctrl+0  markera resultatet som rätt / fel, ta bort markeringen\nF1  användarhandbok\nCtrl+Q  avsluta",
    "Show only this layer":
        "Visa bara detta lager",
    "Show only these {0} layers":
        "Visa bara dessa {0} lager",
    "Design code":
        "Dimensioneringsregler",
    "TBDY 2018 (Turkish Building Earthquake Code)":
        "TBDY 2018 (Turkiets jordbävningsföreskrifter för byggnader)",
    "EN 1998-1:2004 (Eurocode 8, experimental)":
        "EN 1998-1:2004 (Eurokod 8, experimentell)",
    "Wall definition and minimum column prescreen thresholds; applies to the next analysis":
        "Väggdefinition och minsta tröskelvärden för förgranskning av pelare; gäller nästa analys",
    "Design code: {0}. It applies to the next analysis.":
        "Dimensioneringsregler: {0}. Gäller nästa analys.",
    "({0:.12g}, {1:.12g}) WCS · manual":
        "({0:.12g}, {1:.12g}) WCS · manuell",
    "{0} snap · {1} · {2}":
        "fäst {0} · {1} · {2}",
    "Endpoint":
        "Ändpunkt",
    "Midpoint":
        "Mittpunkt",
    "label {0}: {1} #{2}":
        "etikett {0}: {1} nr {2}",
    ", {0} uncertain":
        ", {0} osäkra",
    "uncertain {0}":
        "osäkra {0}",
    "DIMENSION {0}; layer {1}; unresolved DIMLFAC":
        "DIMENSION {0}; lager {1}; DIMLFAC olöst",
    "Beam layer from beam labels: {0} ({1} of {2} beam labels sit next to two parallel lines spaced by their width on this layer). It is selected together with the scale.":
        "Balklager från balketiketterna: {0} ({1} av {2} balketiketter ligger vid två parallella linjer med balkens bredd emellan på detta lager). Det väljs tillsammans med skalan.",

    'Development build': 'Utvecklingsversion',
    'Loading application modules…': 'Läser in programmoduler…',
    'Restoring preferences…': 'Återställer inställningar…',
    'Preparing workspace…': 'Förbereder arbetsytan…',
    'About SCA': 'Om SCA',
    'macOS did not provide an accessible display. Open Structural CAD Analyzer from Finder in your normal desktop session.': 'macOS tillhandahöll ingen tillgänglig skärm. Öppna Structural CAD Analyzer från Finder i din vanliga skrivbordssession.',
    'Drawing region':
        'Ritningsområde',
    'Scale stated by labels':
        'Skala enligt etiketterna',
    "No scale could be suggested for the whole sheet. In this drawing region the column labels indicate the scale {0} (column layer '{1}', {2} matches). Select this region as the analysis region and run the analysis again; the suggestion applies to that region only. Region corners: {3}":
        "Ingen skala kunde föreslås för hela ritningen. I det här ritningsområdet anger pelarnas etiketter skalan {0} (pelarlager '{1}', {2} träffar). Välj området som analysområde och kör analysen igen; förslaget gäller bara det området. Områdets hörn: {3}",
    '{0} drawing regions state a scale — choose…':
        '{0} ritningsområden anger en skala — välj…',
    'Region · {0} · {1} matches':
        'Område · {0} · {1} träffar',
    'Wait until the drawing has loaded':
        'Vänta tills ritningen har lästs in',
    'Unit evidence':
        'Underlag för enhet',
    'not stated':
        'ej angiven',
    'The DXF header says {0}, but the measured column sizes indicate {1}. This conflict is not resolved automatically.':
        'DXF-huvudet anger {0}, men de uppmätta pelarmåtten tyder på {1}. Konflikten löses inte automatiskt.',
    'The verified column sizes point to different units, so no unit is chosen automatically.':
        'De verifierade pelarmåtten pekar på olika enheter; ingen enhet väljs automatiskt.',
    'Columns are drawn only with separate lines; the unit is not inferred from lines alone.':
        'Pelarna är ritade endast med separata linjer; enheten härleds inte enbart från linjer.',
    'The DXF header states a unit that automatic selection does not support.':
        'DXF-huvudet anger en enhet som automatiskt val inte stöder.',
    'Automatic selection needs at least {0} independent column sections, one of them a verified rectangle; this drawing area gave {1}.':
        'Automatiskt val kräver minst {0} oberoende pelarsektioner, varav en verifierad rektangel; detta ritningsområde gav {1}.',
    'The verified sizes do not fit the column size range in any supported unit.':
        'De verifierade måtten passar inte pelarintervallet i någon enhet som stöds.',
    'What you can do: if you know the drawing unit, choose it in the Unit list and run the analysis again (the report keeps this warning); or calibrate the scale from a known distance; or select a region that contains more labelled columns.':
        'Vad du kan göra: om du känner ritningens enhet, välj den i enhetslistan och kör analysen igen (rapporten behåller varningen); eller kalibrera skalan från ett känt avstånd; eller välj ett område med fler märkta pelare.',
    'Header: {0} · Geometry: {1} · Sources: {2}/{3}':
        'Huvud: {0} · Geometri: {1} · Källor: {2}/{3}',
    'Unit indicated by geometry':
        'Enhet enligt geometrin',
    'Independent column sections':
        'Oberoende pelarsektioner',
    'Verified samples':
        'Verifierade prov',
    'Stop code':
        'Stoppkod',
    'Finding group':
        'Fyndgrupp',
    '{0} findings · {1} distinct source handles. Double-click to list them.':
        '{0} fynd · {1} olika käll-handles. Dubbelklicka för att lista dem.',
    'Findings':
        'Fynd',
    'Distinct source handles':
        'Olika käll-handles',
    'The drawing changed on disk while the language was changed; previous results were discarded.':
        'Ritningen ändrades på disken medan språket byttes; tidigare resultat förkastades.',
    'Language':
        'Språk',
    'Results carried over':
        'Resultaten överfördes',
    "These results were computed before the language change. Their codes and labels follow the new language; the engine's own reasons stay in the language the analysis ran in. Run the analysis again to have them in the new language.":
        'Resultaten beräknades före språkbytet. Koder och etiketter följer det nya språket; motorns egna motiveringar står kvar på analysens språk. Kör analysen igen för att få dem på det nya språket.',
    'Results carried over to the new language; engine reasons keep the language of the analysis.':
        'Resultaten överfördes till det nya språket; motorns motiveringar behåller analysens språk.',
    'The carried results do not belong to the reopened drawing or analysis region; they were discarded. Run the analysis again.':
        'De överförda resultaten hör inte till den återöppnade ritningen eller analysområdet; de förkastades. Kör analysen igen.',
    'The drawing could not be opened again after the language change; previous results were discarded.':
        'Ritningen kunde inte öppnas igen efter språkbytet; tidigare resultat förkastades.',
    'missing or unreadable':
        'saknas eller kan inte läsas',
    'Export refused':
        'Exporten avvisades',
    'The drawing on disk is no longer the version this output belongs to (analysed SHA-256 {0}…, on disk: {1}). Nothing was written. Open the drawing again and run the analysis on the current file.':
        'Ritningen på disken är inte längre den version som denna utdata hör till (analyserad SHA-256 {0}…, på disken: {1}). Inget skrevs. Öppna ritningen igen och kör analysen på den aktuella filen.',
    'Source file':
        'Källfil',
    'Results belong to the previous version':
        'Resultaten hör till föregående version',
    'The file on disk changed after the analysis (analysed SHA-256 {0}…, on disk: {1}). These results belong to the previous version of the file; exports are disabled. Open the drawing again and run the analysis on the current file.':
        'Filen på disken ändrades efter analysen (analyserad SHA-256 {0}…, på disken: {1}). Dessa resultat hör till filens föregående version; exporten är avstängd. Öppna ritningen igen och kör analysen på den aktuella filen.',
    'Results belong to the previous version of the file (analysed SHA-256 {0}…); exports are disabled.':
        'Resultaten hör till filens föregående version (analyserad SHA-256 {0}…); exporten är avstängd.',
    'shown':
        'visas',
    'not resolved in viewport':
        'inte upplöst i vyn',
    ' · four source LINEs; closed WCS contour':
        ' · fyra käll-LINE; sluten WCS-kontur',
    'no approximate label or note':
        'ingen närliggande etikett eller anteckning',
    'source tag {0} #{1} · {2}':
        'källetikett {0} #{1} · {2}',
    '{0} undecided geometries: beams {1}, vertical elements {2}, label-free wall candidates {3}; in two lists {4}; also decided elsewhere {5}':
        '{0} obestämda geometrier: balkar {1}, vertikala element {2}, väggkandidater utan etikett {3}; i två listor {4}; avgjorda på annat ställe {5}',
    'Competing hypotheses':
        'Konkurrerande hypoteser',
    'Beam uncertainty rate':
        'Osäkerhetsandel balkar',
    'Vertical uncertainty rate':
        'Osäkerhetsandel vertikala element',
    'Uncertain inventory':
        'Osäkerhetsinventering',
    'Each record needs human review; none is a verified member or a decided non-member':
        'Varje post kräver mänsklig granskning; ingen är ett verifierat element eller ett avgjort icke-element',
    'One record per source geometry across every result list':
        'En post per källgeometri över alla resultatlistor',
    'Report keys':
        'Rapportnycklar',
    # Finding codes that reached the results table untranslated (Beta 3 language audit).
    'Axis label not matched':
        'Axelbeteckning inte matchad',
    'Layers not recognised automatically':
        'Lager som inte kändes igen automatiskt',
    'Whole drawing analysed as one plan':
        'Hela ritningen analyserad som en plan',
    'Beam or wall: not distinguishable':
        'Balk eller vägg: kan inte särskiljas',
    'Yes':
        'Ja',
    'No':
        'Nej',
    'Conditional scale hypothesis':
        'Villkorlig skalhypotes',
    'Unverified dimension':
        'Ej verifierat mått',
    'Exact geometry':
        'Exakt geometri',
    'Not enough free disk space. Free some space or choose another drive, then export again.':
        'Inte tillräckligt med ledigt diskutrymme. Frigör utrymme eller välj en annan enhet och exportera igen.',
    'No permission to write in this folder. Choose a folder you own, e.g. Documents.':
        'Ingen skrivbehörighet i den här mappen. Välj en egen mapp, t.ex. Dokument.',
    'The folder does not exist or is not reachable. Choose another folder.':
        'Mappen finns inte eller kan inte nås. Välj en annan mapp.',
    'The file could not be written.':
        'Filen kunde inte skrivas.',
    'Nothing else was changed; an existing file with this name was kept.':
        'Inget annat ändrades; en befintlig fil med detta namn behölls.',
    'Choose a .dxf or .dwg file. Other formats (PDF, images, text) cannot be analysed; save the plan as DXF in your CAD program first.':
        'Välj en .dxf- eller .dwg-fil. Andra format (PDF, bilder, text) kan inte analyseras; spara först planen som DXF i ert CAD-program.',
    'The file is empty (0 bytes). It may still be copying or downloading; wait until it is complete, or save it again in your CAD program.':
        'Filen är tom (0 byte). Den kanske fortfarande kopieras eller laddas ned; vänta tills den är klar, eller spara den igen i ert CAD-program.',
    'The file is empty (0 bytes).':
        'Filen är tom (0 byte).',
    'Unit ambiguous':
        'Enhet tvetydig',
    'Calibration invalid':
        'Kalibrering ogiltig',
    'unrecognized':
        'inte igenkänd',
    'unitless':
        'utan enhet',
    'inches':
        'tum',
    'feet':
        'fot',
    'miles':
        'engelska mil',
    'unsupported code':
        'kod som inte stöds',
    'unset':
        'inte angiven',
    'European drawings (also the sample plans demo_IT, demo_ES and demo_SV): choose Analysis → Design code → EN 1998-1 before analysing; European beam labels and wall layer names are recognised only under that profile.':
        'Europeiska ritningar (även exempelritningarna demo_IT, demo_ES och demo_SV): välj Analys → Dimensioneringsregler → EN 1998-1 före analysen; europeiska balketiketter och lagernamn för väggar känns igen bara med denna profil.',
}
