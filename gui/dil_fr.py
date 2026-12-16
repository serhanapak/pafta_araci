"""French interface text (English source text -> French).

Terms follow docs/terim_sozlugu.md (verified multilingual table).
Strings without an entry fall back to English. Not yet reviewed by a native-speaking engineer.
"""

FR = {
    "{0}. {1} · {2} columns":
        "{0}. {1} · {2} poteaux",
    "untitled plan":
        "plan sans titre",
    " · same title, {0} of {1} from the left":
        " · même titre, {0} sur {1} depuis la gauche",
    "Unlabeled":
        "Sans étiquette",
    "Candidate":
        "Candidat",
    "Source geometry has not been classified as an axis":
        "La géométrie source n'a pas été classée comme axe",
    "Inclined line not supported":
        "Ligne inclinée non prise en charge",
    "Inclined axis geometry not supported":
        "Géométrie d'axe inclinée non prise en charge",
    "Axis piece joined to a bubble; unresolved":
        "Segment d'axe relié à une bulle ; non résolu",
    "Header unit not supported":
        "Unité de l'en-tête non prise en charge",
    "User calibration":
        "Étalonnage par l'utilisateur",
    "Calibration: several consistent references":
        "Étalonnage : plusieurs références cohérentes",
    "Calibration: single reference":
        "Étalonnage : une seule référence",
    "Overlap of vertical outlines not decidable":
        "Chevauchement de contours verticaux non décidable",
    "Same vertical outline drawn more than once":
        "Même contour vertical dessiné plusieurs fois",
    "System check…":
        "Vérification du système…",
    "System check":
        "Vérification du système",
    "Item":
        "Élément",
    "Value":
        "Valeur",
    "Vertical outlines overlap in plan":
        "Des contours verticaux se chevauchent en plan",
    "Vertical elements form separate groups":
        "Les éléments verticaux forment des groupes séparés",
    "Group is a scaled copy of another":
        "Groupe copie à l'échelle d'un autre",
    "Same element layout repeated":
        "Même disposition d'éléments répétée",
    "Group separation on the threshold":
        "Séparation des groupes sur le seuil",
    "Section label differs from drawn section":
        "L'étiquette de section diffère de la section dessinée",
    "Section labels differ by a common factor":
        "Les étiquettes de section diffèrent d'un facteur commun",
    "Section labels could not be related to detected elements":
        "Étiquettes de section non rattachées aux éléments détectés",
    "Vertical-element count is an interval":
        "Le décompte des éléments verticaux est un intervalle",
    "overlapping outlines: {0} to {1} separate elements":
        "contours qui se chevauchent : {0} à {1} éléments distincts",
    "unknown":
        "inconnu",
    "{0:.1f} GB":
        "{0:.1f} Go",
    "Low (8 GB class or ≤ 2 cores)":
        "Faible (classe 8 Go ou ≤ 2 cœurs)",
    "Medium":
        "Moyenne",
    "High (≥ 16 GB and ≥ 6 cores)":
        "Élevée (≥ 16 Go et ≥ 6 cœurs)",
    "No OpenGL graphics context (headless or driver missing)":
        "Aucun contexte graphique OpenGL (sans écran ou pilote absent)",
    "software renderer (drawn by the processor)":
        "rendu logiciel (dessiné par le processeur)",
    "Operating system":
        "Système d'exploitation",
    "Python / Qt":
        "Python / Qt",
    "Memory (total / free)":
        "Mémoire (totale / libre)",
    "Memory used by SCA":
        "Mémoire utilisée par SCA",
    "Processor cores":
        "Cœurs du processeur",
    "Graphics (GPU)":
        "Graphique (GPU)",
    "Machine class":
        "Classe de machine",
    "Single-core speed score":
        "Score de vitesse mono-cœur",
    "{0:.1f} million operations/s (compares machines only)":
        "{0:.1f} millions d'opérations/s (sert seulement à comparer les machines)",
    "Memory of the open drawing":
        "Mémoire du dessin ouvert",
    "the open drawing is released before another is read":
        "le dessin ouvert est libéré avant d'en lire un autre",
    "memory is returned to the system after each analysis":
        "la mémoire est rendue au système après chaque analyse",
    "the analysis runs at low priority so the window stays responsive":
        "l'analyse tourne en basse priorité pour que la fenêtre reste réactive",
    "a warning is shown when an analysis may not fit in free memory":
        "un avertissement s'affiche si une analyse risque de ne pas tenir en mémoire libre",
    "Adaptations in force":
        "Adaptations actives",
    "Graphics use":
        "Usage graphique",
    "The drawing is painted by Qt's raster engine on every machine; analysis results never depend on the graphics card.":
        "Le dessin est peint par le moteur raster de Qt sur chaque machine ; les résultats d'analyse ne dépendent jamais de la carte graphique.",
    "Low memory":
        "Mémoire insuffisante",
    "The analysis of this drawing is expected to need about {0:.1f} GB more memory; {1:.1f} GB is free. The computer may slow down sharply. Close other programs before continuing.\n\nStart the analysis anyway?":
        "L'analyse de ce dessin devrait demander environ {0:.1f} Go de mémoire en plus ; {1:.1f} Go sont libres. L'ordinateur peut fortement ralentir. Fermez d'autres programmes avant de continuer.\n\nLancer l'analyse quand même ?",
    'Work area':
        'Zone de travail',
    'Switch between light and dark work area':
        'Basculer entre zone de travail claire et sombre',
    'source drawing axes':
        'axes du dessin source',
    'estimated from column centres':
        'estimés à partir des centres des poteaux',
    'Whole element inside the region':
        'Élément entièrement dans la zone',
    'Whole sheet; carrier blocks flattened':
        'Feuille entière ; blocs porteurs décomposés',
    'not reported':
        'non indiqué',
    'Conditional pre-screen':
        'Pré-contrôle conditionnel',
    'Not assessed':
        'Non évalué',
    'raw CAD units':
        'unités CAO brutes',
    'single reference':
        'une seule référence',
    'several consistent references':
        'plusieurs références concordantes',
    'Sheet type':
        'Type de feuille',
    'Not a formwork plan?':
        'Pas un plan de coffrage ?',
    "The sheet's own titles name sections, details or other drawings, not a floor formwork plan (e.g. '{0}'). Choosing a unit by hand analyses it anyway, and the counts will include non-structural shapes such as furniture or stair outlines.":
        "Les titres de la feuille désignent des coupes, des détails ou d'autres dessins, pas un plan de coffrage d'étage (p. ex. '{0}'). Si vous choisissez l'unité à la main, l'analyse a lieu quand même et les comptes incluront des formes non porteuses comme le mobilier ou les contours d'escalier.",
    'Theme':
        'Thème',
    'Follow the system':
        'Suivre le système',
    'Light':
        'Clair',
    'Dark':
        'Sombre',
    'The file was not found. It may have been moved, renamed or deleted.':
        'Le fichier est introuvable. Il a peut-être été déplacé, renommé ou supprimé.',
    'The file cannot be read: no permission. Copy it to a folder you own and open the copy.':
        'Impossible de lire le fichier : autorisation refusée. Copiez-le dans un dossier personnel et ouvrez la copie.',
    'Not enough memory to read this drawing. Close other programs, or save only the needed plan to a new file.':
        "Mémoire insuffisante pour lire ce dessin. Fermez d'autres programmes ou enregistrez uniquement le plan nécessaire dans un nouveau fichier.",
    'The DWG file could not be read. Save it as DXF in your CAD program (or run AUDIT / RECOVER first) and open the DXF.':
        "Le fichier DWG n'a pas pu être lu. Enregistrez-le en DXF dans votre logiciel de CAO (après AUDIT / RECOVER si besoin) et ouvrez le DXF.",
    'The file is damaged or is not a DXF drawing. Run AUDIT / RECOVER in your CAD program, save it again and retry.':
        "Le fichier est endommagé ou n'est pas un dessin DXF. Lancez AUDIT / RECOVER dans votre logiciel de CAO, enregistrez de nouveau et réessayez.",
    'Technical detail:':
        'Détail technique :',
    "\nDWG reader: ACadSharp {0}; status {1}; notices {2}; review required={3}\n":
        "\nLecteur DWG : ACadSharp {0} ; état {1} ; avis {2} ; vérification requise={3}\n",
    " Cancellation requested for the running analysis.":
        " Annulation demandée pour l'analyse en cours.",
    " · ACadSharp · {0} reader notices":
        " · ACadSharp · {0} avis du lecteur",
    "(handle unavailable)":
        "(handle indisponible)",
    "(source INSERT handle unavailable)":
        "(handle de l'INSERT source indisponible)",
    "(source handle unavailable)":
        "(handle source indisponible)",
    "({0}, {1}) → ({2}, {3}) raw units":
        "({0}; {1}) → ({2}; {3}) unités brutes",
    "1 · Select region":
        "1 · Choisir la zone",
    "2 · Analyze region":
        "2 · Analyser la zone",
    ": review the original source geometry and the technical details panel.":
        " : vérifiez la géométrie source d'origine et le panneau des détails techniques.",
    "; custom calibration {0}: 1 {1} = {2:.12g} raw CAD units; physical scale is user-supplied, not independently verified":
        " ; étalonnage personnalisé {0} : 1 {1} = {2:.12g} unités CAO brutes ; l'échelle physique est fournie par l'utilisateur, non vérifiée de façon indépendante",
    "; geometry matching tolerances: {0}":
        " ; tolérances d'appariement géométrique : {0}",
    "; physical prescreen: {0}":
        " ; présélection physique : {0}",
    "; text override {0!r}":
        " ; texte de remplacement {0!r}",
    "A CAD drawing is already loading":
        "Un dessin CAO est déjà en cours de chargement",
    "A calibration for this same file hash is saved for a different WCS region; it was not loaded.":
        "Un étalonnage pour ce même hachage de fichier est enregistré pour une autre zone SCG ; il n'a pas été chargé.",
    "A saved calibration exists for an earlier file hash; it was not loaded.":
        "Un étalonnage enregistré existe pour un hachage de fichier antérieur ; il n'a pas été chargé.",
    "A valid SHA-256 digest is required":
        "Un condensé SHA-256 valide est requis",
    "Absolute uncertainty (same unit)":
        "Incertitude absolue (même unité)",
    "Active calibration belongs to a different WCS region; analysis stopped":
        "L'étalonnage actif appartient à une autre zone SCG ; analyse arrêtée",
    "Active calibration cleared. Saved calibration history remains available for review.":
        "Étalonnage actif effacé. L'historique des étalonnages enregistrés reste consultable.",
    "Add checked proposals":
        "Ajouter les propositions cochées",
    "Add entered reference":
        "Ajouter la référence saisie",
    "Add largest consistent group":
        "Ajouter le plus grand groupe cohérent",
    "Add largest local group":
        "Ajouter le plus grand groupe local",
    "Added {0} drawing-derived proposal(s). Check consistency; these do not establish physical truth.":
        "{0} proposition(s) issue(s) du dessin ajoutée(s). Vérifiez la cohérence ; elles n'établissent pas la réalité physique.",
    "Adds every usable DIMENSION in the largest numerical-scale group; it does not apply the scale.":
        "Ajoute toutes les cotes (DIMENSION) utilisables du plus grand groupe d'échelle numérique ; n'applique pas l'échelle.",
    "Adds only usable DIMENSION proposals whose definition points lie in the selected WCS region. This does not apply or physically verify the scale.":
        "Ajoute uniquement les propositions DIMENSION utilisables dont les points de définition sont dans la zone SCG choisie. L'échelle n'est ni appliquée ni vérifiée physiquement.",
    "Advanced: enter WCS coordinates manually":
        "Avancé : saisir les coordonnées SCG à la main",
    "Analysis":
        "Analyse",
    "Analysis DXF exported: {0}":
        "DXF d'analyse exporté : {0}",
    "Analysis cancelled; partial output discarded":
        "Analyse annulée ; résultat partiel abandonné",
    "Analysis complete · candidate semantics and unit warnings are shown below":
        "Analyse terminée · les éléments candidats et les avertissements d'unité sont affichés ci-dessous",
    "Analysis error":
        "Erreur d'analyse",
    "Analysis failed; details are in the results panel":
        "Échec de l'analyse ; détails dans le panneau des résultats",
    "Analysis handle":
        "Handle d'analyse",
    "Analysis handles":
        "Handles d'analyse",
    "Analysis input does not match the verified source content":
        "Les données d'analyse ne correspondent pas au contenu source vérifié",
    "Analysis input; independent of visibility":
        "Donnée d'analyse ; indépendante de la visibilité",
    "Analysis layer inputs":
        "Calques d'entrée de l'analyse",
    "Analysis region changed; previous results were cleared.":
        "Zone d'analyse modifiée ; les résultats précédents ont été effacés.",
    "Analysis region changed; the previous region calibration was cleared.":
        "Zone d'analyse modifiée ; l'étalonnage de la zone précédente a été effacé.",
    "Analysis region selected in WCS coordinates":
        "Zone d'analyse choisie en coordonnées SCG",
    "Analysis results":
        "Résultats de l'analyse",
    "Analysis running in background…":
        "Analyse en arrière-plan…",
    "Analysis stopped":
        "Analyse arrêtée",
    "Analysis stopped: calibration references conflict or are insufficient":
        "Analyse arrêtée : références d'étalonnage contradictoires ou insuffisantes",
    "Analysis stopped: unit could not be selected safely":
        "Analyse arrêtée : l'unité n'a pas pu être choisie de façon sûre",
    "Analysis-region clipping for display only; the motor supplied a coordinate, not source line endpoints":
        "Découpage par la zone d'analyse pour l'affichage seulement ; le moteur a fourni une coordonnée, pas les extrémités des lignes source",
    "Analyze selected region":
        "Analyser la zone choisie",
    "Analyze whole drawing as one floor plan":
        "Analyser tout le dessin comme un seul plan d'étage",
    "Apply calibration":
        "Appliquer l'étalonnage",
    "Approximate geometry measurement":
        "Mesure géométrique approximative",
    "Approximate label evidence":
        "Indice d'étiquette approximatif",
    "Approximate section-note evidence":
        "Indice de section approximatif",
    "Aspect ratio":
        "Rapport des côtés",
    "Auto (safe)":
        "Auto (sûr)",
    "Automatic":
        "Automatique",
    "Automatic geometry choice; header recognized":
        "Choix géométrique automatique ; en-tête reconnu",
    "Automatic geometry choice; header unavailable":
        "Choix géométrique automatique ; en-tête indisponible",
    "Automatic geometry-based selection":
        "Sélection automatique par la géométrie",
    "Automatic layer detection":
        "Détection automatique des calques",
    "Automatic mode stops on unit ambiguity. Explicit units remain identified as user assumptions.":
        "Le mode automatique s'arrête en cas d'unité ambiguë. Les unités explicites restent marquées comme hypothèses de l'utilisateur.",
    "Automatic unit safety stopped the analysis. Review the source and choose an explicit unit only when appropriate; the resulting report will retain the conflict warning. ":
        "La sécurité d'unité automatique a arrêté l'analyse. Vérifiez la source et ne choisissez une unité explicite que si elle convient ; le rapport conservera l'avertissement de conflit. ",
    "Axes":
        "Axes",
    "Axis finding":
        "Recherche des axes",
    "Axis origin":
        "Origine des axes",
    "Axis symbol":
        "Symbole d'axe",
    "Axis {0}; source label: {1}":
        "Axe {0} ; étiquette source : {1}",
    "Beam candidate":
        "Poutre candidate",
    "Beam geometry":
        "Géométrie de poutre",
    "Beam geometry {0:03d}":
        "Géométrie de poutre {0:03d}",
    "Beam-axis diagnostics":
        "Diagnostic des axes de poutres",
    "Beams":
        "Poutres",
    "Boundary review required":
        "Vérification du contour requise",
    "CAD drawing could not be opened":
        "Le dessin CAO n'a pas pu être ouvert",
    "CAD drawings (*.dxf *.dwg)":
        "Dessins CAO (*.dxf *.dwg)",
    "CAD load failed":
        "Échec du chargement CAO",
    "Calibrate":
        "Étalonner",
    "Calibrate custom scale…":
        "Étalonner une échelle personnalisée…",
    "Calibrate drawing scale":
        "Étalonner l'échelle du dessin",
    "Calibration":
        "Étalonnage",
    "Calibration analysis region must be finite WCS bounds":
        "La zone d'analyse de l'étalonnage doit avoir des limites SCG finies",
    "Calibration applied and saved for this {0}":
        "Étalonnage appliqué et enregistré pour ce {0}",
    "Calibration applied but could not be saved: {0}":
        "Étalonnage appliqué mais non enregistré : {0}",
    "Calibration applied; source hash unavailable, so it was not saved":
        "Étalonnage appliqué ; hachage source indisponible, il n'a donc pas été enregistré",
    "Calibration belongs to a selected region; clear it or analyse that region":
        "L'étalonnage appartient à une zone choisie ; effacez-le ou analysez cette zone",
    "Calibration consistency tolerance":
        "Tolérance de cohérence de l'étalonnage",
    "Calibration history unavailable: {0}":
        "Historique des étalonnages indisponible : {0}",
    "Calibration invalid: {0}":
        "Étalonnage non valide : {0}",
    "Calibration is inconsistent; analysis stopped":
        "Étalonnage incohérent ; analyse arrêtée",
    "Calibration not applied: every reference endpoint must lie inside the selected WCS region.":
        "Étalonnage non appliqué : chaque extrémité de référence doit se trouver dans la zone SCG choisie.",
    "Calibration point selection cancelled":
        "Choix des points d'étalonnage annulé",
    "Calibration reference endpoints must lie inside the selected WCS region":
        "Les extrémités des références d'étalonnage doivent se trouver dans la zone SCG choisie",
    "Calibration references":
        "Références d'étalonnage",
    "Calibration scope: selected WCS analysis region. Dimensions outside this region remain visible for context and are excluded from bulk proposal actions.":
        "Portée de l'étalonnage : zone d'analyse SCG choisie. Les cotes hors de cette zone restent visibles pour le contexte et sont exclues des actions groupées.",
    "Calibration status":
        "État de l'étalonnage",
    "Calibration store contains a non-object record":
        "Le registre d'étalonnage contient un enregistrement qui n'est pas un objet",
    "Calibration store contains a non-object reference":
        "Le registre d'étalonnage contient une référence qui n'est pas un objet",
    "Calibration store contains an invalid reference: {0}":
        "Le registre d'étalonnage contient une référence non valide : {0}",
    "Calibration store contains an invalid source record":
        "Le registre d'étalonnage contient un enregistrement source non valide",
    "Calibration store has an unsupported or invalid format":
        "Le registre d'étalonnage a un format non pris en charge ou non valide",
    "Calibration store physical-evidence metadata conflicts":
        "Métadonnées de preuve physique contradictoires dans le registre d'étalonnage",
    "Calibration store physical-verification flag is invalid":
        "Indicateur de vérification physique non valide dans le registre d'étalonnage",
    "Calibration store reference has an unsupported source type":
        "Une référence du registre d'étalonnage a un type de source non pris en charge",
    "Calibration store reference has invalid WCS coordinates":
        "Une référence du registre d'étalonnage a des coordonnées SCG non valides",
    "Calibration store reference has invalid physical distance":
        "Une référence du registre d'étalonnage a une distance physique non valide",
    "Calibration store reference has invalid uncertainty":
        "Une référence du registre d'étalonnage a une incertitude non valide",
    "Calibration store reference has invalid unit or source provenance":
        "Une référence du registre d'étalonnage a une unité ou une provenance non valide",
    "Calibration store reference is missing required fields":
        "Une référence du registre d'étalonnage n'a pas les champs requis",
    "Calibration was not applied because the selected WCS region changed while the dialog was open.":
        "L'étalonnage n'a pas été appliqué car la zone SCG choisie a changé pendant que la fenêtre était ouverte.",
    "Cancel active interaction":
        "Annuler l'interaction en cours",
    "Cancel analysis":
        "Annuler l'analyse",
    "Cancellation requested; work will stop at the next safe checkpoint and partial results will be discarded":
        "Annulation demandée ; le travail s'arrêtera au prochain point sûr et les résultats partiels seront abandonnés",
    "Cancelled":
        "Annulé",
    "Category":
        "Catégorie",
    "Class confidence":
        "Confiance de la classe",
    "Classification categories; not verified physical member counts":
        "Catégories de classement ; pas des nombres d'éléments physiques vérifiés",
    "Clear active calibration":
        "Effacer l'étalonnage actif",
    "Clear calibration":
        "Effacer l'étalonnage",
    "Clear the active scale hypothesis and stale analysis; saved calibration history is retained":
        "Effacer l'hypothèse d'échelle active et l'analyse périmée ; l'historique des étalonnages est conservé",
    "Closed axis-bubble cycle {0:03d}":
        "Cycle fermé de bulle d'axe {0:03d}",
    "Closed axis-bubble cycle {0:03d} · {1}":
        "Cycle fermé de bulle d'axe {0:03d} · {1}",
    "Closed source WCS outline; grid label {0} #{1}":
        "Contour SCG source fermé ; étiquette de quadrillage {0} n°{1}",
    "Closed source contour; geometric shape candidate only · raw CAD units":
        "Contour source fermé ; forme géométrique candidate seulement · unités CAO brutes",
    "Closing after the current read or analysis reaches a safe cancellation checkpoint…":
        "Fermeture quand la lecture ou l'analyse en cours atteint un point d'annulation sûr…",
    "Column candidate":
        "Poteau candidat",
    "Column-center reference":
        "Référence de centre de poteau",
    "Columns":
        "Poteaux",
    "Controls source drawing visibility only. Analysis input layers are selected above; analysis overlays are controlled separately in the results panel.":
        "Contrôle seulement la visibilité du dessin source. Les calques d'entrée de l'analyse sont choisis ci-dessus ; les surcouches d'analyse se règlent dans le panneau des résultats.",
    "Coordinate reference {0:03d} · provisional label {1}":
        "Référence de coordonnées {0:03d} · étiquette provisoire {1}",
    "Coordinates":
        "Coordonnées",
    "Counters":
        "Compteurs",
    "DIMENSION {0}; layer {1}; style {2}; {3}{4}; drawing-derived proposal only":
        "DIMENSION {0} ; calque {1} ; style {2} ; {3}{4} ; proposition issue du dessin uniquement",
    "DIMLFAC={0:g} (effective modelspace factor {1:g})":
        "DIMLFAC={0:g} (facteur effectif dans l'espace objet {1:g})",
    "DXF $INSUNITS={0} ({1}); geometric hypothesis: {2}; analysis unit: {3}; geometry and coordinates remain {4}":
        "DXF $INSUNITS={0} ({1}) ; hypothèse géométrique : {2} ; unité d'analyse : {3} ; la géométrie et les coordonnées restent en {4}",
    "DXF definition points; type unsupported":
        "Points de définition DXF ; type non pris en charge",
    "DXF drawings (*.dxf)":
        "Dessins DXF (*.dxf)",
    "DXF file to open":
        "Fichier DXF à ouvrir",
    "DXF type":
        "Type DXF",
    "Details":
        "Détails",
    "Dim source drawing behind results":
        "Atténuer le dessin source derrière les résultats",
    "Dimension diagnostics":
        "Diagnostic des cotes",
    "Dimension-based scale proposals · inspect every group and conflict":
        "Propositions d'échelle à partir des cotes · examinez chaque groupe et conflit",
    "Displayed extent":
        "Étendue affichée",
    "Distinct WCS reference spans":
        "Portées de référence SCG distinctes",
    "Drag a rectangle to select a region in world coordinates":
        "Faites glisser un rectangle pour choisir une zone en coordonnées du monde",
    "Drawing changed while a read-only working snapshot was being created":
        "Le dessin a changé pendant la création d'une copie de travail en lecture seule",
    "Drawing changed while it was being loaded; loaded data was discarded":
        "Le dessin a changé pendant son chargement ; les données chargées ont été abandonnées",
    "Drawing content changed during analysis; the result was discarded":
        "Le contenu du dessin a changé pendant l'analyse ; le résultat a été abandonné",
    "Drawing header and geometry disagree on units":
        "L'en-tête et la géométrie du dessin ne s'accordent pas sur les unités",
    "Drawing information":
        "Informations sur le dessin",
    "Drawing information…":
        "Informations sur le dessin…",
    "Drawing point selection is unavailable until a drawing is loaded.":
        "Le choix de points est indisponible tant qu'aucun dessin n'est chargé.",
    "Drawing scale requires unit review":
        "L'échelle du dessin demande une vérification de l'unité",
    "Drawing-derived section dimensions":
        "Dimensions de section issues du dessin",
    "ESTIMATE · not source CAD":
        "ESTIMATION · pas une géométrie CAO source",
    "End support evidence":
        "Indice d'appui aux extrémités",
    "Endpoint and segment-midpoint snaps are available near visible geometry. Dimension proposals are drawing-derived hypotheses, not independent physical proof. {0}":
        "L'accrochage aux extrémités et aux milieux est disponible près de la géométrie visible. Les propositions issues des cotes sont des hypothèses tirées du dessin, pas une preuve physique indépendante. {0}",
    "Engine layer mapping":
        "Correspondance des calques du moteur",
    "Enter both X and Y coordinates":
        "Saisissez les coordonnées X et Y",
    "Enter one or more known physical distances between raw WCS points":
        "Saisissez une ou plusieurs distances physiques connues entre des points SCG bruts",
    "Enter the source of the independently known physical distance.":
        "Indiquez la source de la distance physique connue de façon indépendante.",
    "Error":
        "Erreur",
    "Estimate · {0} column centers":
        "Estimation · {0} centres de poteaux",
    "Evidence":
        "Indices",
    "Evidence class":
        "Classe d'indice",
    "Evidence level":
        "Niveau d'indice",
    "Exact geometry measurement":
        "Mesure géométrique exacte",
    "Explicit analysis layer mapping":
        "Correspondance explicite des calques d'analyse",
    "Explicit user attestation only. Drawing dimensions and DIMLFAC proposals cannot qualify.":
        "Attestation explicite de l'utilisateur uniquement. Les cotes du dessin et les propositions DIMLFAC ne sont pas admises.",
    "Explicitly export unverified column-center references as dashed geometry on the separate AKS_TAHMIN layer":
        "Exporter explicitement les références de centres de poteaux non vérifiées en tireté sur le calque séparé AKS_TAHMIN",
    "Exploded LINE/TEXT measurement candidates · review source geometry; not calibration proof":
        "Candidats de mesure LINE/TEXT éclatés · vérifiez la géométrie source ; pas une preuve d'étalonnage",
    "Export analysis DXF":
        "Exporter le DXF d'analyse",
    "Export analysis DXF…":
        "Exporter le DXF d'analyse…",
    "Export failed":
        "Échec de l'export",
    "Extent meaning":
        "Signification de l'étendue",
    "File":
        "Fichier",
    "File: {0}\nDXF version: {1}\n$INSUNITS raw header code: {2!r} (metadata only; no unit inference)\n\nModelspace entities: {3:,}\nDisplayed geometry instances: {4:,}\nDisplayed layers: {5}\nLoad: {6:.3f}s parse + {7:.3f}s scene build\nRSS increase / process peak: {8} / {9} MiB\n\n{10}\nDisplayed types: {11}\n\nNot rendered / unsupported counts: {12}\n\nDisplay limitations: curve tessellation is approximate; text glyphs use local system font metrics; entity linetype/lineweight and some annotative/dynamic block behavior are not fully reproduced. This is a read-only review viewport, not a CAD editor or analysis result.":
        "Fichier : {0}\nVersion DXF : {1}\nCode brut $INSUNITS de l'en-tête : {2!r} (métadonnée seulement ; aucune unité déduite)\n\nEntités de l'espace objet : {3:,}\nInstances de géométrie affichées : {4:,}\nCalques affichés : {5}\nChargement : {6:.3f}s lecture + {7:.3f}s construction de la scène\nHausse RSS / pic du processus : {8} / {9} Mio\n\n{10}\nTypes affichés : {11}\n\nNombres non rendus / non pris en charge : {12}\n\nLimites de l'affichage : la tessellation des courbes est approximative ; les glyphes utilisent les polices du système ; les types et épaisseurs de ligne des entités et certains comportements de blocs annotatifs/dynamiques ne sont pas entièrement reproduits. C'est une vue de contrôle en lecture seule, pas un éditeur CAO ni un résultat d'analyse.",
    "Filter layers…":
        "Filtrer les calques…",
    "Finding":
        "Constat",
    "Fit drawing":
        "Ajuster le dessin",
    "Fit drawing (F)":
        "Ajuster le dessin (F)",
    "Floor plans found by their titles (… KALIP PLANI) and the columns above them. Choosing one selects its region; check the frame before analysing.":
        "Plans d'étage trouvés par leurs titres (… KALIP PLANI) et les poteaux au-dessus. En choisir un sélectionne sa zone ; vérifiez le cadre avant l'analyse.",
    "Geometric score={0}; alternatives={1}; alternative geometry={2}; text WCS={3}; text bounds={4}; witness segments={5}; baseline segments={6}; scale intervals={7}; Drawing-internal hypothesis only; independently verify before entering a physical reference.":
        "Score géométrique={0} ; alternatives={1} ; géométrie alternative={2} ; texte SCG={3} ; limites du texte={4} ; segments témoins={5} ; segments de base={6} ; intervalles d'échelle={7} ; Hypothèse interne au dessin uniquement ; vérifiez de façon indépendante avant de saisir une référence physique.",
    "Geometric shape":
        "Forme géométrique",
    "Geometric shape confidence":
        "Confiance de la forme géométrique",
    "Geometric shape only · physical wall type unverified":
        "Forme géométrique seulement · type physique de voile non vérifié",
    "Geometric unit evidence is conflicting":
        "Les indices géométriques d'unité sont contradictoires",
    "Geometric unit hypothesis":
        "Hypothèse géométrique d'unité",
    "Geometry matching scale warning":
        "Avertissement d'échelle de l'appariement géométrique",
    "Geometry measurement unit":
        "Unité de mesure géométrique",
    "Grid label":
        "Étiquette de quadrillage",
    "Grid label WCS":
        "SCG de l'étiquette de quadrillage",
    "Grid label handle":
        "Handle de l'étiquette de quadrillage",
    "Grid label layer":
        "Calque de l'étiquette de quadrillage",
    "Group {0} ({1})":
        "Groupe {0} ({1})",
    "Handle / layer":
        "Handle / calque",
    "Header $INSUNITS={0} ({1}); this does not verify the selected physical unit.":
        "En-tête $INSUNITS={0} ({1}) ; cela ne vérifie pas l'unité physique choisie.",
    "Header unit":
        "Unité de l'en-tête",
    "Header units are unset/unspecified; calibration remains a user hypothesis.":
        "Les unités de l'en-tête ne sont pas définies ; l'étalonnage reste une hypothèse de l'utilisateur.",
    "Hide All":
        "Tout masquer",
    "Horizontal":
        "Horizontal",
    "I independently verified this distance from an external physical reference":
        "J'ai vérifié cette distance de façon indépendante à partir d'une référence physique externe",
    "INSERT chain":
        "Chaîne d'INSERT",
    "INSUNITS unset":
        "INSUNITS non défini",
    "Information":
        "Information",
    "Initial raw-coordinate view window":
        "Fenêtre de vue initiale en coordonnées brutes",
    "Insufficient geometric evidence for selected unit":
        "Indices géométriques insuffisants pour l'unité choisie",
    "Known physical distance":
        "Distance physique connue",
    "L-shaped contour":
        "Contour en L",
    "Label references were inconsistent; scale not used":
        "Références d'étiquettes incohérentes ; échelle non utilisée",
    "Label rejection diagnostics":
        "Diagnostic des étiquettes rejetées",
    "Label scale could not be used: {0}":
        "L'échelle des étiquettes n'a pas pu être utilisée : {0}",
    "Label scale not used; choose a unit or calibrate manually":
        "Échelle des étiquettes non utilisée ; choisissez une unité ou étalonnez à la main",
    "Layer":
        "Calque",
    "Layers":
        "Calques",
    "Load saved calibration":
        "Charger l'étalonnage enregistré",
    "Loaded read-only · {0:.2f}s · {1}":
        "Chargé en lecture seule · {0:.2f}s · {1}",
    "Loaded read-only · {0:.2f}s · {1} unsupported/unrendered entity instances · {2}":
        "Chargé en lecture seule · {0:.2f}s · {1} instances d'entités non prises en charge/non rendues · {2}",
    "Loaded saved references for the exact source path and content hash. Review before applying.":
        "Références enregistrées chargées pour le même chemin source et le même hachage de contenu. Vérifiez avant d'appliquer.",
    "Low evidence · not a source axis":
        "Indice faible · pas un axe source",
    "Low-evidence references":
        "Références à indice faible",
    "MINSERT placement":
        "Placement MINSERT",
    "Measurement confidence":
        "Confiance de la mesure",
    "Measurement unit basis":
        "Base d'unité de mesure",
    "Multi-column axis estimates":
        "Estimations d'axes à plusieurs poteaux",
    "Multiple DIMENSION scale groups occur inside this region; select a spatially coherent subregion or choose references individually.":
        "Plusieurs groupes d'échelle DIMENSION se trouvent dans cette zone ; choisissez une sous-zone spatialement cohérente ou choisissez les références une à une.",
    "Multiple numerical scale groups lie in this region. Select a spatially coherent subregion or choose proposals individually.":
        "Plusieurs groupes d'échelle numérique se trouvent dans cette zone. Choisissez une sous-zone spatialement cohérente ou les propositions une à une.",
    "Next: choose the unit, then Analysis → Select analysis region around one floor plan and Analyze selected region (or Analyze whole drawing if the file is a single plan)":
        "Ensuite : choisissez l'unité, puis Analyse → Choisir la zone d'analyse autour d'un plan d'étage et Analyser la zone choisie (ou Analyser tout le dessin si le fichier contient un seul plan)",
    "No analysis result":
        "Aucun résultat d'analyse",
    "No calibration references entered":
        "Aucune référence d'étalonnage saisie",
    "No calibration references entered. {0}":
        "Aucune référence d'étalonnage saisie. {0}",
    "No drawing":
        "Aucun dessin",
    "No multi-geometry scale group.":
        "Aucun groupe d'échelle à plusieurs géométries.",
    "No result":
        "Aucun résultat",
    "No result yet":
        "Pas encore de résultat",
    "No successful analysis result is available to export":
        "Aucun résultat d'analyse réussi à exporter",
    "No usable DIMENSION reference lies in this region. Use a known local WCS span instead.":
        "Aucune référence DIMENSION utilisable dans cette zone. Utilisez plutôt une portée SCG locale connue.",
    "No usable DIMENSION reference lies inside the selected region; use a known local WCS span instead.":
        "Aucune référence DIMENSION utilisable dans la zone choisie ; utilisez plutôt une portée SCG locale connue.",
    "No usable dimension-based scale group was found.":
        "Aucun groupe d'échelle utilisable à partir des cotes n'a été trouvé.",
    "No usable dimension-derived scale proposal was found.":
        "Aucune proposition d'échelle utilisable issue des cotes n'a été trouvée.",
    "None recorded":
        "Rien d'enregistré",
    "Not checked":
        "Non contrôlé",
    "Not selected":
        "Non choisi",
    "Not stated":
        "Non indiqué",
    "Objects":
        "Objets",
    "One reference; not cross-checked and not physically verified.":
        "Une seule référence ; non recoupée et non vérifiée physiquement.",
    "Only DXF and DWG drawings are supported":
        "Seuls les dessins DXF et DWG sont pris en charge",
    "Open CAD drawing":
        "Ouvrir un dessin CAO",
    "Open DXF (Ctrl+O)":
        "Ouvrir un DXF (Ctrl+O)",
    "Open DXF / DWG…":
        "Ouvrir DXF / DWG…",
    "Open a DXF or DWG before analysis":
        "Ouvrez un DXF ou un DWG avant l'analyse",
    "Open a drawing before calibrating its scale":
        "Ouvrez un dessin avant d'étalonner son échelle",
    "Original WCS region":
        "Zone SCG d'origine",
    "Original message":
        "Message d'origine",
    "Owner-reviewed project measurements support drawing-derived section dimensions. Independent physical verification and physical prescreens remain separate.":
        "Les mesures du projet vérifiées par le propriétaire appuient les dimensions de section issues du dessin. La vérification physique indépendante et les présélections physiques restent distinctes.",
    "Paired line geometry":
        "Géométrie de lignes appariées",
    "Paired source LINE handles":
        "Handles des LINE source appariées",
    "Parent INSERT handle":
        "Handle de l'INSERT parent",
    "Physical beam verified":
        "Poutre physique vérifiée",
    "Physical dimensions":
        "Dimensions physiques",
    "Physical distance":
        "Distance physique",
    "Physical prescreen reason":
        "Motif de la présélection physique",
    "Physical prescreen status":
        "État de la présélection physique",
    "Physical scale confidence":
        "Confiance de l'échelle physique",
    "Physical section dimensions (scale hypothesis)":
        "Dimensions physiques de section (hypothèse d'échelle)",
    "Physical type":
        "Type physique",
    "Pick WCS point {0} in the viewport; ESC cancels point selection.":
        "Choisissez le point SCG {0} dans la vue ; Échap annule le choix.",
    "Pick point {0} on drawing…":
        "Choisir le point {0} sur le dessin…",
    "Pick point {0}; endpoint/midpoint snaps are active. ESC cancels.":
        "Choisissez le point {0} ; accrochage extrémité/milieu actif. Échap annule.",
    "Placement ID":
        "ID de placement",
    "Placement column":
        "Colonne de placement",
    "Placement row":
        "Ligne de placement",
    "Point selection cancelled; calibration references were unchanged.":
        "Choix de point annulé ; les références d'étalonnage n'ont pas changé.",
    "Point {0}":
        "Point {0}",
    "Pre-screen: {0}":
        "Présélection : {0}",
    "Properties":
        "Propriétés",
    "Property":
        "Propriété",
    "Proximity candidate only":
        "Candidat par proximité seulement",
    "Quit":
        "Quitter",
    "Raw WCS axis endpoints":
        "Extrémités brutes de l'axe SCG",
    "Raw corners WCS":
        "Coins bruts SCG",
    "Raw dimensions":
        "Dimensions brutes",
    "Raw section dimensions":
        "Dimensions brutes de section",
    "Raw span":
        "Portée brute",
    "Raw units per physical unit":
        "Unités brutes par unité physique",
    "Raw world coordinate in the source drawing":
        "Coordonnée du monde brute dans le dessin source",
    "Raw → candidate":
        "Brut → candidat",
    "Re-running with label scale {0}, column layer {1}…":
        "Nouvelle analyse avec l'échelle des étiquettes {0}, calque des poteaux {1}…",
    "Read-only desktop DXF viewer prototype":
        "Prototype de visionneuse DXF de bureau en lecture seule",
    "Reading CAD drawing…":
        "Lecture du dessin CAO…",
    "Reason":
        "Motif",
    "Reason code / text":
        "Code / texte du motif",
    "Rectangular contour":
        "Contour rectangulaire",
    "Reference not added: {0}":
        "Référence non ajoutée : {0}",
    "Reference source":
        "Source de la référence",
    "Reference {0}":
        "Référence {0}",
    "Region":
        "Zone",
    "Region selection is too small":
        "La zone choisie est trop petite",
    "Region set to '{0}'. Check the orange frame, then Analyze selected region.":
        "Zone réglée sur « {0} ». Vérifiez le cadre orange, puis Analyser la zone choisie.",
    "Region: not selected":
        "Zone : non choisie",
    "Region: whole drawing (single floor plan)":
        "Zone : tout le dessin (un seul plan d'étage)",
    "Regulatory status":
        "État réglementaire",
    "Remove selected":
        "Retirer la sélection",
    "Result":
        "Résultat",
    "Review status":
        "État de la vérification",
    "Run the existing analysis engine without blocking the interface":
        "Lancer le moteur d'analyse sans bloquer l'interface",
    "Running existing engine…":
        "Moteur en cours…",
    "SOURCE CAD geometry":
        "Géométrie CAO SOURCE",
    "Saved calibration record is invalid: {0}":
        "L'enregistrement d'étalonnage est non valide : {0}",
    "Saved references loaded for the exact source path and hash; {0}. Review before applying.":
        "Références enregistrées chargées pour le même chemin source et le même hachage ; {0}. Vérifiez avant d'appliquer.",
    "Scale evidence level":
        "Niveau d'indice de l'échelle",
    "Scale found in column labels":
        "Échelle trouvée dans les étiquettes de poteaux",
    "Scale group":
        "Groupe d'échelle",
    "Scale groups":
        "Groupes d'échelle",
    "Scale hypotheses (raw/cm)":
        "Hypothèses d'échelle (brut/cm)",
    "Scale source":
        "Source de l'échelle",
    "Scope is determined only from DIMENSION WCS definition points and the selected analysis rectangle.":
        "La portée est déterminée uniquement par les points de définition SCG des DIMENSION et le rectangle d'analyse choisi.",
    "Scope note: {0} DIMENSION object(s) occur in block definitions and are not included in modelspace scale proposals.":
        "Note de portée : {0} objet(s) DIMENSION se trouvent dans des définitions de blocs et ne sont pas inclus dans les propositions d'échelle de l'espace objet.",
    "Section note evidence":
        "Indice de la note de section",
    "Section note within notation precision; unresolved":
        "Note de section dans la précision de notation ; non résolu",
    "Select a rectangular analysis region first, or use Analysis → Analyze whole drawing as one floor plan":
        "Choisissez d'abord une zone d'analyse rectangulaire, ou utilisez Analyse → Analyser tout le dessin comme un seul plan d'étage",
    "Select analysis region (drag rectangle)":
        "Choisir la zone d'analyse (glisser un rectangle)",
    "Select analysis region…":
        "Choisir la zone d'analyse…",
    "Select or enter both WCS points A and B before adding this reference.":
        "Choisissez ou saisissez les deux points SCG A et B avant d'ajouter cette référence.",
    "Select the source layer used by the {0} analysis. This is independent of source-layer visibility.":
        "Choisissez le calque source utilisé par l'analyse « {0} ». Indépendant de la visibilité des calques source.",
    "Selected analysis unit":
        "Unité d'analyse choisie",
    "Selected source text · handle {0}":
        "Texte source choisi · handle {0}",
    "Selected unit conflicts with drawing header":
        "L'unité choisie contredit l'en-tête du dessin",
    "Selected unit differs from geometric hypothesis":
        "L'unité choisie diffère de l'hypothèse géométrique",
    "Selected {0} · source handle {1}":
        "{0} choisi · handle source {1}",
    "Selection source":
        "Source de la sélection",
    "Separate output required":
        "Sortie séparée requise",
    "Severity":
        "Gravité",
    "Show All":
        "Tout afficher",
    "Show or hide {0} analysis overlays; source drawing layers are controlled separately":
        "Afficher ou masquer les surcouches d'analyse « {0} » ; les calques du dessin source se règlent séparément",
    "Show source drawing":
        "Afficher le dessin source",
    "Show/hide layer {0}":
        "Afficher/masquer le calque {0}",
    "Some geometry was excluded by region policy":
        "Une partie de la géométrie a été exclue par la règle de zone",
    "Source / provenance":
        "Source / provenance",
    "Source A={0}; B={1}; calibration A={2}; B={3}; DIMENSION measurement={4}; DIMTYPE={5}; coordinate basis={6}; DIMLFAC raw={7}; effective={8}; raw override={9!r}":
        "Source A={0} ; B={1} ; étalonnage A={2} ; B={3} ; mesure DIMENSION={4} ; DIMTYPE={5} ; base des coordonnées={6} ; DIMLFAC brut={7} ; effectif={8} ; remplacement brut={9!r}",
    "Source WCS outline vertices":
        "Sommets du contour SCG source",
    "Source axes":
        "Axes source",
    "Source axis":
        "Axe source",
    "Source axis {0:03d} · {1}":
        "Axe source {0:03d} · {1}",
    "Source closed-cycle topology":
        "Topologie de cycle fermé source",
    "Source cycle handles":
        "Handles du cycle source",
    "Source drawing changed after it was loaded; reload before analysis":
        "Le dessin source a changé après son chargement ; rechargez-le avant l'analyse",
    "Source drawing label matched":
        "Étiquette du dessin source associée",
    "Source drawing remains read-only; generated DXF output is temporary":
        "Le dessin source reste en lecture seule ; le DXF produit est temporaire",
    "Source drawing semantic candidate":
        "Élément candidat du dessin source",
    "Source entity INSERT contexts":
        "Contextes INSERT de l'entité source",
    "Source entity type":
        "Type d'entité source",
    "Source geometry supports conflicting standard unit hypotheses. The selected unit remains an analysis assumption, not a verified physical scale.":
        "La géométrie source appuie des hypothèses d'unité standard contradictoires. L'unité choisie reste une hypothèse d'analyse, pas une échelle physique vérifiée.",
    "Source geometry type":
        "Type de géométrie source",
    "Source geometry {0}{1}; dimensions {2} raw drawing units; {3}":
        "Géométrie source {0}{1} ; dimensions {2} unités brutes du dessin ; {3}",
    "Source handle":
        "Handle source",
    "Source handle unresolved":
        "Handle source non résolu",
    "Source handles":
        "Handles source",
    "Source handles unavailable":
        "Handles source indisponibles",
    "Source label handle":
        "Handle de l'étiquette source",
    "Source label layer":
        "Calque de l'étiquette source",
    "Source label text":
        "Texte de l'étiquette source",
    "Source layer visibility is independent":
        "La visibilité des calques source est indépendante",
    "Source layers":
        "Calques source",
    "Source of the known physical distance":
        "Source de la distance physique connue",
    "Source relation resolved":
        "Relation source résolue",
    "Source relations":
        "Relations source",
    "Source semantic evidence":
        "Indice de sens dans la source",
    "Source symbol topology · excluded from beam results":
        "Topologie de symbole source · exclue des résultats de poutres",
    "Source topology review":
        "Vérification de la topologie source",
    "Source topology · excluded from beam candidates":
        "Topologie source · exclue des poutres candidates",
    "Source-axis geometry diagnostics":
        "Diagnostic de géométrie des axes source",
    "Status":
        "État",
    "Structural CAD Analyzer — {0}":
        "Structural CAD Analyzer — {0}",
    "Summary":
        "Résumé",
    "Supporting source handles":
        "Handles source à l'appui",
    "T-shaped contour":
        "Contour en T",
    "Technical axis candidate":
        "Axe technique candidat",
    "Technical axis record":
        "Enregistrement technique d'axe",
    "Technical class":
        "Classe technique",
    "Technical finding code":
        "Code technique du constat",
    "Technical geometry status":
        "État technique de la géométrie",
    "Technical region policy":
        "Règle technique de zone",
    "Technical shape code":
        "Code technique de forme",
    "Technical source-label status":
        "État technique de l'étiquette source",
    "Text handle / value":
        "Handle / valeur du texte",
    "The active calibration changed; previous analysis results were cleared.":
        "L'étalonnage actif a changé ; les résultats d'analyse précédents ont été effacés.",
    "The current engine stage completed; no partial result was accepted.":
        "L'étape actuelle du moteur est terminée ; aucun résultat partiel n'a été accepté.",
    "The header and geometry-based unit hypothesis disagree. Physical units remain unresolved.":
        "L'en-tête et l'hypothèse d'unité géométrique ne s'accordent pas. Les unités physiques restent non résolues.",
    "The original source entity could not be resolved with sufficient confidence.":
        "L'entité source d'origine n'a pas pu être résolue avec une confiance suffisante.",
    "The selected analysis unit conflicts with the DXF header. The selected unit was retained; physical units remain unverified.":
        "L'unité d'analyse choisie contredit l'en-tête DXF. L'unité choisie a été conservée ; les unités physiques restent non vérifiées.",
    "The selected unit differs from the geometry-based hypothesis. No automatic unit override was applied.":
        "L'unité choisie diffère de l'hypothèse géométrique. Aucun remplacement automatique de l'unité n'a été appliqué.",
    "The source drawing cannot be used as the analysis output target.":
        "Le dessin source ne peut pas servir de cible de sortie de l'analyse.",
    "The unit could not be determined automatically, but {0} column labels agree with the drawn shapes at one standard scale:\n\n    Scale: {1}  ({2:g} cm per drawing unit)\n    Column layer: {3}\n    Labels read: {4}\n\nCheck the title block (e.g. 1/50). If it matches, the analysis will use this scale as a calibration. It is read from the drawing, not physically verified; the report keeps that warning.\n\nAnalyse with this scale?":
        "L'unité n'a pas pu être déterminée automatiquement, mais {0} étiquettes de poteaux s'accordent avec les formes dessinées à une échelle standard :\n\n    Échelle : {1}  ({2:g} cm par unité de dessin)\n    Calque des poteaux : {3}\n    Étiquettes lues : {4}\n\nVérifiez le cartouche (p. ex. 1/50). S'il correspond, l'analyse utilisera cette échelle comme étalonnage. Elle est lue dans le dessin, non vérifiée physiquement ; le rapport conserve cet avertissement.\n\nAnalyser avec cette échelle ?",
    "There is not enough independent geometry to validate the selected unit. Physical dimensions remain unverified.":
        "Il n'y a pas assez de géométrie indépendante pour valider l'unité choisie. Les dimensions physiques restent non vérifiées.",
    "These are drawing-derived hypotheses, grouped by overlapping display-rounding intervals and distinct source handles; repeated graphics are not independent proof. ":
        "Ce sont des hypothèses issues du dessin, regroupées par intervalles d'arrondi d'affichage qui se chevauchent et par handles source distincts ; des graphismes répétés ne sont pas une preuve indépendante. ",
    "This file holds {0} floor plans: pick one in the Plan list of the Analysis toolbar (analysing the whole file as one plan is meaningless)":
        "Ce fichier contient {0} plans d'étage : choisissez-en un dans la liste Plan de la barre d'outils Analyse (analyser tout le fichier comme un seul plan n'a pas de sens)",
    'This file holds one floor plan beside other titled drawings (sections, details, tables): pick it in the Plan list of the Analysis toolbar so that only the plan is analysed':
        "Ce fichier contient un plan d'étage à côté d'autres dessins titrés (coupes, détails, tableaux) : choisissez-le dans la liste Plan de la barre d'outils Analyse pour n'analyser que le plan",
    "This vertical geometry is an analysis candidate; its physical structural type is unresolved.":
        "Cette géométrie verticale est un candidat d'analyse ; son type structurel physique n'est pas résolu.",
    "Topology evidence":
        "Indice de topologie",
    "U-shaped contour":
        "Contour en U",
    "UNIT AMBIGUOUS · automatic unit selection stopped":
        "UNITÉ AMBIGUË · sélection automatique de l'unité arrêtée",
    "UNIT AMBIGUOUS — automatic analysis stopped; no unit was inferred":
        "UNITÉ AMBIGUË — analyse automatique arrêtée ; aucune unité n'a été déduite",
    "UNIT UNVERIFIED · DXF $INSUNITS={0} ({1}); header metadata does not verify physical units":
        "UNITÉ NON VÉRIFIÉE · DXF $INSUNITS={0} ({1}) ; les métadonnées de l'en-tête ne vérifient pas les unités physiques",
    "UNIT: CALIBRATION INCONSISTENT — analysis stopped":
        "UNITÉ : ÉTALONNAGE INCOHÉRENT — analyse arrêtée",
    "UNIT: not analyzed":
        "UNITÉ : non analysée",
    "Uncertain":
        "Incertain",
    "Uncertainty":
        "Incertitude",
    "Unclassified source-axis geometry":
        "Géométrie d'axe source non classée",
    "Unit":
        "Unité",
    "Unit confidence":
        "Confiance de l'unité",
    "Unit confidence details":
        "Détails de la confiance de l'unité",
    "Unit safety":
        "Sécurité d'unité",
    "Unit selection and DXF header conflict remain visible here":
        "Le choix d'unité et le conflit avec l'en-tête DXF restent visibles ici",
    "Unit status code":
        "Code d'état de l'unité",
    "Unit status unavailable — analysis failed":
        "État de l'unité indisponible — échec de l'analyse",
    "Unit status: not analyzed":
        "État de l'unité : non analysée",
    "Unresolved":
        "Non résolu",
    "Use when the file contains a single floor plan only (no sections or details); no region selection needed":
        "À utiliser seulement si le fichier contient un seul plan d'étage (sans coupes ni détails) ; pas de choix de zone nécessaire",
    "User-selected unit":
        "Unité choisie par l'utilisateur",
    "User-selected unit agrees with header":
        "L'unité choisie par l'utilisateur concorde avec l'en-tête",
    "User-selected unit conflicts with header":
        "L'unité choisie par l'utilisateur contredit l'en-tête",
    "User-selected unit conflicts with header and geometry hypothesis":
        "L'unité choisie par l'utilisateur contredit l'en-tête et l'hypothèse géométrique",
    "User-selected unit; header unit unknown":
        "Unité choisie par l'utilisateur ; unité de l'en-tête inconnue",
    "User-supplied calibration is an explicit scale hypothesis. WCS coordinates and geometry remain raw; INSUNITS conflicts and physical-check restrictions remain active. Physical evidence is user-attested, not software-audited.":
        "L'étalonnage fourni par l'utilisateur est une hypothèse d'échelle explicite. Les coordonnées SCG et la géométrie restent brutes ; les conflits INSUNITS et les restrictions de contrôle physique restent actifs. La preuve physique est attestée par l'utilisateur, non auditée par le logiciel.",
    "Vertical":
        "Vertical",
    "Vertical candidate {0:03d} · {1}":
        "Candidat vertical {0:03d} · {1}",
    "Vertical classes: columns {0}":
        "Classes verticales : poteaux {0}",
    "Vertical geometry":
        "Géométrie verticale",
    "Vertical geometry paths: {0} column-path records + {1} dedicated-wall-path records; {2} unique vertical geometries. Beam pairs {3} geometric + {4} uncertain; Axis motor separately: {5} vertical / {6} horizontal ({7})":
        "Chemins de géométrie verticale : {0} enregistrements par la voie poteau + {1} par la voie voile ; {2} géométries verticales uniques. Paires de poutres {3} géométriques + {4} incertaines ; moteur des axes séparément : {5} vertical / {6} horizontal ({7})",
    "Vertical-element class requires review":
        "La classe de l'élément vertical demande une vérification",
    "View":
        "Affichage",
    "View tools":
        "Outils d'affichage",
    "WCS aligned definition points":
        "Points de définition SCG alignés",
    "WCS closed outline; paired source LINEs {0}; grid-label TEXT #{1}; not classified as a beam":
        "Contour SCG fermé ; LINE source appariées {0} ; TEXT d'étiquette de quadrillage n°{1} ; non classé comme poutre",
    "WCS coordinate {0}; source geometry":
        "Coordonnée SCG {0} ; géométrie source",
    "WCS coordinate {0}; supporting columns {1}; support spread {2}":
        "Coordonnée SCG {0} ; poteaux à l'appui {1} ; dispersion de l'appui {2}",
    "WCS coordinates; raw drawing units":
        "Coordonnées SCG ; unités brutes du dessin",
    "WCS point {0}":
        "Point SCG {0}",
    "WCS region: {0:.3f}, {1:.3f} — {2:.3f}, {3:.3f}":
        "Zone SCG : {0:.3f}, {1:.3f} — {2:.3f}, {3:.3f}",
    "WCS span":
        "Portée SCG",
    "WCS witness points projected along OCS dimension direction":
        "Points témoins SCG projetés selon la direction de cote SCO",
    "Wait for or cancel the current analysis before changing the region.":
        "Attendez la fin de l'analyse en cours ou annulez-la avant de changer la zone.",
    "Wait for or cancel the running analysis before clearing calibration.":
        "Attendez la fin de l'analyse en cours ou annulez-la avant d'effacer l'étalonnage.",
    "Wait for the current analysis to finish before opening another drawing":
        "Attendez la fin de l'analyse en cours avant d'ouvrir un autre dessin",
    "Wall candidates":
        "Voiles candidats",
    "Wall shape {0:03d} · {1}":
        "Forme de voile {0:03d} · {1}",
    "Wall-shape candidate":
        "Forme de voile candidate",
    "Wall-type candidate":
        "Type de voile candidat",
    "Walls":
        "Voiles",
    "Warning":
        "Avertissement",
    "Whole drawing = one plan":
        "Tout le dessin = un plan",
    "Witness + baseline handles":
        "Handles témoins + de base",
    "Write estimated axes to DXF (AKS_TAHMIN)":
        "Écrire les axes estimés dans le DXF (AKS_TAHMIN)",
    "X {0:,.3f}   Y {1:,.3f}   (raw drawing units)":
        "X {0:,.3f}   Y {1:,.3f}   (unités brutes du dessin)",
    "X —   Y —   (raw drawing units)":
        "X —   Y —   (unités brutes du dessin)",
    "Zoom in":
        "Zoom avant",
    "Zoom in (+)":
        "Zoom avant (+)",
    "Zoom out":
        "Zoom arrière",
    "Zoom out (−)":
        "Zoom arrière (−)",
    "bbox {0}, {1} — {2}, {3} raw units":
        "bbox {0}; {1} — {2}; {3} unités brutes",
    "boundary review {0}":
        "vérification du contour {0}",
    "display text unavailable":
        "texte d'affichage indisponible",
    "free WCS point · no snap within 14 screen pixels":
        "point SCG libre · aucun accrochage à moins de 14 pixels",
    "no detail heading":
        "pas de titre de détail",
    "non-finite WCS definition point":
        "point de définition SCG non fini",
    "non-finite dimension measurement or projected point":
        "mesure de cote ou point projeté non fini",
    "non-positive or non-finite dimension data":
        "données de cote nulles, négatives ou non finies",
    "original definition points retained":
        "points de définition d'origine conservés",
    "owner-reviewed drawing scale":
        "échelle du dessin vérifiée par le propriétaire",
    "section note {0} #{1}":
        "note de section {0} n°{1}",
    "selected region and exact source hash":
        "zone choisie et hachage source exact",
    "unrepresentable dimension scale proposal":
        "proposition d'échelle de cote non représentable",
    "unverified scale hypothesis":
        "hypothèse d'échelle non vérifiée",
    "user-attested external references":
        "références externes attestées par l'utilisateur",
    "virtual/no handle":
        "virtuel/sans handle",
    "wall candidates {0}":
        "voiles candidats {0}",
    "whole drawing and exact source hash":
        "tout le dessin et hachage source exact",
    "zero DIMLFAC cannot produce a usable length proposal":
        "un DIMLFAC nul ne peut pas donner une longueur utilisable",
    "{0} dimension-derived scale group(s) are listed; none is applied.":
        "{0} groupe(s) d'échelle issu(s) des cotes listé(s) ; aucun n'est appliqué.",
    "{0} distinct WCS spans; numerical consistency only, not physical verification.":
        "{0} portées SCG distinctes ; cohérence numérique seulement, pas de vérification physique.",
    "{0} distinct references are user-attested as externally verified. The software has not independently audited those sources.":
        "{0} références distinctes sont attestées par l'utilisateur comme vérifiées à l'extérieur. Le logiciel n'a pas audité ces sources.",
    "{0} errors, {1} warnings, {2} notes. Counts are geometric candidates, not verified members.":
        "{0} erreurs, {1} avertissements, {2} notes. Les nombres sont des candidats géométriques, pas des éléments vérifiés.",
    "{0} multi-geometry groups; largest: {1}":
        "{0} groupes à plusieurs géométries ; le plus grand : {1}",
    "{0} paired beams ({1} with a source label)":
        "{0} poutres appariées ({1} avec une étiquette source)",
    "{0} plans found — choose…":
        "{0} plans trouvés — choisir…",
    "{0} to review":
        "{0} à vérifier",
    "{0} vertical elements: ":
        "{0} éléments verticaux : ",
    "{0} wall candidates":
        "{0} voiles candidats",
    "{0} {1}: {2} independent source geometry / {3} labels":
        "{0} {1} : {2} géométries source indépendantes / {3} étiquettes",
    "{0} · source label {1} · physical member unverified":
        "{0} · étiquette source {1} · élément physique non vérifié",
    "{0}: 1 {1} = {2:.12g} raw CAD units. Raw WCS geometry is unchanged. {3}":
        "{0} : 1 {1} = {2:.12g} unités CAO brutes. La géométrie SCG brute n'est pas modifiée. {3}",
    "{0}: conflicting or insufficient references. Analysis will not run.":
        "{0} : références contradictoires ou insuffisantes. L'analyse ne sera pas lancée.",
    "Language / Dil":
        "Langue / Dil",
    "Wait for the current reading or analysis to finish before changing the language.":
        "Attendez la fin de la lecture ou de l'analyse en cours avant de changer de langue.",
    "Interface language for this run (tr, en, de, fr, it, es or sv); read at start-up":
        "Langue de l'interface pour cette exécution (tr, en, de, fr, it, es ou sv) ; lue au démarrage",
    "Use":
        "Utiliser",
    "On":
        "Actif",
    "{0} columns":
        "{0} poteaux",
    "UNIT: CUSTOM {0} · {1:.8g} raw/unit":
        "UNITÉ : PERSONNALISÉE {0} · {1:.8g} brut/unité",
    "UNIT: CUSTOM {0} · {1:.8g} raw/unit · {2}":
        "UNITÉ : PERSONNALISÉE {0} · {1:.8g} brut/unité · {2}",
    "{0} · {1} · {2:,} displayed{3}":
        "{0} · {1} · {2:,} affichés{3}",
    "UNIT: {0} · {1} · {2}":
        "UNITÉ : {0} · {1} · {2}",
    "none":
        "aucun",
    "unavailable":
        "indisponible",
    "unresolved":
        "non résolu",
    "Displayed category":
        "Catégorie affichée",
    "Displayed result":
        "Résultat affiché",
    "Displayed evidence":
        "Indice affiché",
    "Source handle(s)":
        "Handle(s) source",
    "Display details":
        "Détails de l'affichage",
    "Please upload only the reinforced-concrete formwork plan of a single floor. Uploading architectural plans, sections, rebar details or mixed sheets may lead to incorrect analysis results.\n\nPrepare the plan in AutoCAD as a separate DWG/DXF file (WBLOCK). Then open it: File → Open DXF / DWG… (Ctrl+O), a recent file, or drag a .dxf / .dwg file here.":
        "Veuillez charger uniquement le plan de coffrage en béton armé d'un seul niveau. Le chargement de plans d'architecture, de coupes, de détails de ferraillage ou de feuilles mixtes peut entraîner des résultats d'analyse erronés.\n\nPréparez le plan dans AutoCAD comme fichier DWG/DXF séparé (WBLOCK). Ouvrez-le ensuite : Fichier → Ouvrir DXF / DWG… (Ctrl+O), un fichier récent, ou glissez un fichier .dxf / .dwg ici.",
    "Recent files":
        "Fichiers récents",
    "Export element list (CSV)…":
        "Exporter la liste des éléments (CSV)…",
    "Columns, walls and beams with labels, sizes and classes, for a spreadsheet":
        "Poteaux, voiles et poutres avec étiquettes, dimensions et classes, pour un tableur",
    "CSV tables (*.csv)":
        "Tableaux CSV (*.csv)",
    "{0} elements written to {1}":
        "{0} éléments écrits dans {1}",
    "Search results: label, class, handle… (Ctrl+F)":
        "Rechercher dans les résultats : étiquette, classe, handle… (Ctrl+F)",
    "Search results":
        "Rechercher dans les résultats",
    "Help":
        "Aide",
    "User guide…":
        "Guide d'utilisation…",
    "User guide":
        "Guide d'utilisation",
    "Close":
        "Fermer",
    "◀ Previous uncertain":
        "◀ Incertain précédent",
    "Next uncertain ▶":
        "Incertain suivant ▶",
    "Go to the previous uncertain item (Shift+F3)":
        "Aller à l'élément incertain précédent (Shift+F3)",
    "Go to the next uncertain item (F3)":
        "Aller à l'élément incertain suivant (F3)",
    "Next uncertain item":
        "Élément incertain suivant",
    "Previous uncertain item":
        "Élément incertain précédent",
    "No uncertain items in the results":
        "Aucun élément incertain dans les résultats",
    "Uncertain item {0} of {1}":
        "Élément incertain {0} sur {1}",
    "{0} s":
        "{0} s",
    "{0} min {1} s":
        "{0} min {1} s",
    "{0} · {1} · {2}":
        "{0} · {1} · {2}",
    "{0} {1}":
        "{0} {1}",
    "reading the drawing":
        "lecture du dessin",
    "columns":
        "poteaux",
    "walls":
        "voiles",
    "beams":
        "poutres",
    "classifying columns and walls":
        "classement des poteaux et des voiles",
    "axes":
        "axes",
    "writing the result":
        "écriture du résultat",
    "Check":
        "Contrôle",
    "You marked this result as correct":
        "Vous avez marqué ce résultat comme correct",
    "You marked this result as wrong":
        "Vous avez marqué ce résultat comme faux",
    "Not checked yet: right-click, or Ctrl+1 correct / Ctrl+2 wrong":
        "Pas encore contrôlé : clic droit, ou Ctrl+1 correct / Ctrl+2 faux",
    "Select a result row first":
        "Choisissez d'abord une ligne de résultat",
    "This row has no source handle; it cannot be marked":
        "Cette ligne n'a pas de handle source ; elle ne peut pas être marquée",
    "The check could not be saved: {0}":
        "Le contrôle n'a pas pu être enregistré : {0}",
    "Checked results in this drawing: {0} correct, {1} wrong":
        "Résultats contrôlés dans ce dessin : {0} corrects, {1} faux",
    "Mark as correct (Ctrl+1)":
        "Marquer comme correct (Ctrl+1)",
    "Mark as wrong (Ctrl+2)":
        "Marquer comme faux (Ctrl+2)",
    "Clear check mark (Ctrl+0)":
        "Effacer la marque de contrôle (Ctrl+0)",
    "Mark result as correct":
        "Marquer le résultat comme correct",
    "Mark result as wrong":
        "Marquer le résultat comme faux",
    "Clear check mark":
        "Effacer la marque de contrôle",
    "Open error log folder":
        "Ouvrir le dossier du journal d'erreurs",
    "The error log folder could not be created: {0}":
        "Le dossier du journal d'erreurs n'a pas pu être créé : {0}",
    "Could not open error log folder":
        "Impossible d’ouvrir le dossier du journal",
    "The system file manager did not open this folder:\n{0}\n\nUse Copy path to open it manually.":
        "Le gestionnaire de fichiers n’a pas ouvert ce dossier :\n{0}\n\nUtilisez Copier le chemin pour l’ouvrir manuellement.",
    "Copy path":
        "Copier le chemin",
    "Export check marks (JSON)…":
        "Exporter les marques de contrôle (JSON)…",
    "Your correct/wrong marks for this drawing, without file names, as ground truth":
        "Vos marques correct/faux pour ce dessin, sans nom de fichier, comme vérité terrain",
    "No check marks for this drawing yet":
        "Aucune marque de contrôle pour ce dessin",
    "JSON files (*.json)":
        "Fichiers JSON (*.json)",
    "{0} check marks written to {1}":
        "{0} marques de contrôle écrites dans {1}",
    "Quick start…":
        "Démarrage rapide…",
    "Quick start":
        "Démarrage rapide",
    "Keyboard and mouse…":
        "Clavier et souris…",
    "Keyboard and mouse":
        "Clavier et souris",
    "1. Open a DXF or DWG (Ctrl+O, Recent files, or drag it onto the window). The source is never changed.\n2. A file with a single plan can use Whole drawing = one plan. If the sheet holds several floor plans, pick one in the Plan list; otherwise use 1 · Select region and drag a rectangle around one floor plan.\n3. Press 2 · Analyze region. If the unit is unclear (e.g. a 1/50 sheet drawn in paper metres), the program offers the scale it reads from the column labels; accept it only if it matches the title block.\n4. Read the Summary row first. Double-click a result row to zoom to it; Ctrl+F searches the results.\n5. File → Export element list (CSV) gives a spreadsheet; Export analysis DXF gives the marked drawing.\n\nEvery class is a candidate found from geometry and labels; an engineer checks it before use.":
        "1. Ouvrez un DXF ou un DWG (Ctrl+O, Fichiers récents, ou glissez-le sur la fenêtre). La source n'est jamais modifiée.\n2. Un fichier à plan unique peut utiliser Tout le dessin = un plan. Si la planche contient plusieurs plans d'étage, choisissez-en un dans la liste Plan ; sinon utilisez 1 · Choisir la zone et tracez un rectangle autour d'un plan.\n3. Appuyez sur 2 · Analyser la zone. Si l'unité est incertaine (p. ex. une planche 1/50 dessinée en mètres papier), le programme propose l'échelle lue dans les étiquettes de poteaux ; acceptez-la seulement si elle correspond au cartouche.\n4. Lisez d'abord la ligne Résumé. Double-cliquez sur une ligne de résultat pour y zoomer ; Ctrl+F cherche dans les résultats.\n5. Fichier → Exporter la liste des éléments (CSV) donne un tableur ; Exporter le DXF d'analyse donne le dessin annoté.\n\nChaque classe est un candidat trouvé à partir de la géométrie et des étiquettes ; un ingénieur la vérifie avant usage.",
    "Ctrl+O  open drawing\nF  fit drawing\n+ / −  zoom\nMouse wheel  zoom at the pointer\nMiddle button drag  pan\nEsc  cancel the current interaction\nCtrl+F  search results\nDouble-click a result  zoom to the element\nF3 / Shift+F3  next / previous uncertain item\nCtrl+1 / Ctrl+2 / Ctrl+0  mark the result correct / wrong, clear the mark\nF1  user guide\nCtrl+Q  quit":
        "Ctrl+O  ouvrir un dessin\nF  ajuster le dessin\n+ / −  zoom\nMolette  zoom sous le pointeur\nGlisser avec le bouton du milieu  déplacer la vue\nÉchap  annuler l'interaction en cours\nCtrl+F  rechercher dans les résultats\nDouble-clic sur un résultat  zoomer sur l'élément\nF3 / Shift+F3  élément incertain suivant / précédent\nCtrl+1 / Ctrl+2 / Ctrl+0  marquer le résultat correct / faux, effacer la marque\nF1  guide d'utilisation\nCtrl+Q  quitter",
    "Show only this layer":
        "Afficher seulement ce calque",
    "Show only these {0} layers":
        "Afficher seulement ces {0} calques",
    "Design code":
        "Règlement de calcul",
    "TBDY 2018 (Turkish Building Earthquake Code)":
        "TBDY 2018 (Règlement parasismique turc des bâtiments)",
    "EN 1998-1:2004 (Eurocode 8, experimental)":
        "EN 1998-1:2004 (Eurocode 8, expérimental)",
    "Wall definition and minimum column prescreen thresholds; applies to the next analysis":
        "Définition du voile et seuils minimaux de présélection des poteaux ; s'applique à la prochaine analyse",
    "Design code: {0}. It applies to the next analysis.":
        "Règlement de calcul : {0}. Il s'applique à la prochaine analyse.",
    "({0:.12g}, {1:.12g}) WCS · manual":
        "({0:.12g}, {1:.12g}) SCG · manuel",
    "{0} snap · {1} · {2}":
        "accrochage {0} · {1} · {2}",
    "Endpoint":
        "Extrémité",
    "Midpoint":
        "Milieu",
    "label {0}: {1} #{2}":
        "étiquette {0} : {1} n°{2}",
    ", {0} uncertain":
        ", {0} incertain(s)",
    "uncertain {0}":
        "incertain {0}",
    "DIMENSION {0}; layer {1}; unresolved DIMLFAC":
        "DIMENSION {0} ; calque {1} ; DIMLFAC non résolu",
    "Beam layer from beam labels: {0} ({1} of {2} beam labels sit next to two parallel lines spaced by their width on this layer). It is selected together with the scale.":
        "Calque des poutres d'après les étiquettes de poutres : {0} ({1} des {2} étiquettes de poutres sont à côté de deux lignes parallèles espacées de leur largeur sur ce calque). Il est choisi avec l'échelle.",

    'Development build': 'Version de développement',
    'Loading application modules…': 'Chargement des modules…',
    'Restoring preferences…': 'Restauration des préférences…',
    'Preparing workspace…': 'Préparation de l’espace de travail…',
    'About SCA': 'À propos de SCA',
    'macOS did not provide an accessible display. Open Structural CAD Analyzer from Finder in your normal desktop session.': 'macOS ne fournit aucun écran accessible. Ouvrez Structural CAD Analyzer depuis le Finder dans votre session de bureau habituelle.',
    'Drawing region':
        'Zone de dessin',
    'Scale stated by labels':
        'Échelle indiquée par les étiquettes',
    "No scale could be suggested for the whole sheet. In this drawing region the column labels indicate the scale {0} (column layer '{1}', {2} matches). Select this region as the analysis region and run the analysis again; the suggestion applies to that region only. Region corners: {3}":
        "Aucune échelle n'a pu être proposée pour toute la feuille. Dans cette zone de dessin, les étiquettes des poteaux indiquent l'échelle {0} (calque des poteaux '{1}', {2} correspondances). Sélectionnez cette zone comme zone d'analyse et relancez l'analyse ; la proposition ne vaut que pour cette zone. Coins de la zone : {3}",
    '{0} drawing regions state a scale — choose…':
        '{0} zones de dessin indiquent une échelle — choisir…',
    'Region · {0} · {1} matches':
        'Zone · {0} · {1} correspondances',
    'Wait until the drawing has loaded':
        'Attendez la fin du chargement du dessin',
    'Unit evidence':
        'Éléments sur l’unité',
    'not stated':
        'non indiquée',
    'The DXF header says {0}, but the measured column sizes indicate {1}. This conflict is not resolved automatically.':
        'L’en-tête DXF indique {0}, mais les dimensions mesurées des poteaux indiquent {1}. Ce conflit n’est pas résolu automatiquement.',
    'The verified column sizes point to different units, so no unit is chosen automatically.':
        'Les dimensions vérifiées des poteaux indiquent des unités différentes ; aucune unité n’est choisie automatiquement.',
    'Columns are drawn only with separate lines; the unit is not inferred from lines alone.':
        'Les poteaux ne sont dessinés qu’avec des lignes séparées ; l’unité n’est pas déduite des seules lignes.',
    'The DXF header states a unit that automatic selection does not support.':
        'L’en-tête DXF indique une unité que la sélection automatique ne prend pas en charge.',
    'Automatic selection needs at least {0} independent column sections, one of them a verified rectangle; this drawing area gave {1}.':
        'La sélection automatique exige au moins {0} sections de poteau indépendantes, dont un rectangle vérifié ; cette zone du dessin en a fourni {1}.',
    'The verified sizes do not fit the column size range in any supported unit.':
        'Les dimensions vérifiées n’entrent dans la plage des poteaux dans aucune unité prise en charge.',
    'What you can do: if you know the drawing unit, choose it in the Unit list and run the analysis again (the report keeps this warning); or calibrate the scale from a known distance; or select a region that contains more labelled columns.':
        'Ce que vous pouvez faire : si vous connaissez l’unité du dessin, choisissez-la dans la liste Unité et relancez l’analyse (le rapport conserve cet avertissement) ; ou étalonnez l’échelle à partir d’une distance connue ; ou sélectionnez une zone contenant plus de poteaux étiquetés.',
    'Header: {0} · Geometry: {1} · Sources: {2}/{3}':
        'En-tête : {0} · Géométrie : {1} · Sources : {2}/{3}',
    'Unit indicated by geometry':
        'Unité indiquée par la géométrie',
    'Independent column sections':
        'Sections de poteau indépendantes',
    'Verified samples':
        'Échantillons vérifiés',
    'Stop code':
        'Code d’arrêt',
    'Finding group':
        'Groupe de constats',
    '{0} findings · {1} distinct source handles. Double-click to list them.':
        '{0} constats · {1} handles source distincts. Double-cliquez pour les lister.',
    'Findings':
        'Constats',
    'Distinct source handles':
        'Handles source distincts',
    'The drawing changed on disk while the language was changed; previous results were discarded.':
        'Le dessin a changé sur le disque pendant le changement de langue ; les résultats précédents ont été écartés.',
    'Language':
        'Langue',
    'Results carried over':
        'Résultats conservés',
    "These results were computed before the language change. Their codes and labels follow the new language; the engine's own reasons stay in the language the analysis ran in. Run the analysis again to have them in the new language.":
        'Ces résultats ont été calculés avant le changement de langue. Les codes et libellés suivent la nouvelle langue ; les justifications du moteur restent dans la langue de l’analyse. Relancez l’analyse pour les obtenir dans la nouvelle langue.',
    'Results carried over to the new language; engine reasons keep the language of the analysis.':
        'Résultats conservés dans la nouvelle langue ; les justifications du moteur gardent la langue de l’analyse.',
    'The carried results do not belong to the reopened drawing or analysis region; they were discarded. Run the analysis again.':
        "Les résultats transférés n'appartiennent pas au dessin rouvert ou à la zone d'analyse ; ils ont été écartés. Relancez l'analyse.",
    'The drawing could not be opened again after the language change; previous results were discarded.':
        "Le dessin n'a pas pu être rouvert après le changement de langue ; les résultats précédents ont été écartés.",
    'missing or unreadable':
        'absent ou illisible',
    'Export refused':
        'Export refusé',
    'The drawing on disk is no longer the version this output belongs to (analysed SHA-256 {0}…, on disk: {1}). Nothing was written. Open the drawing again and run the analysis on the current file.':
        "Le dessin sur le disque n'est plus la version à laquelle appartient cette sortie (SHA-256 analysé {0}…, sur le disque : {1}). Rien n'a été écrit. Rouvrez le dessin et relancez l'analyse sur le fichier actuel.",
    'Source file':
        'Fichier source',
    'Results belong to the previous version':
        'Résultats de la version précédente',
    'The file on disk changed after the analysis (analysed SHA-256 {0}…, on disk: {1}). These results belong to the previous version of the file; exports are disabled. Open the drawing again and run the analysis on the current file.':
        "Le fichier sur le disque a changé après l'analyse (SHA-256 analysé {0}…, sur le disque : {1}). Ces résultats appartiennent à la version précédente du fichier ; l'export est désactivé. Rouvrez le dessin et relancez l'analyse sur le fichier actuel.",
    'Results belong to the previous version of the file (analysed SHA-256 {0}…); exports are disabled.':
        "Les résultats appartiennent à la version précédente du fichier (SHA-256 analysé {0}…) ; l'export est désactivé.",
    'shown':
        'affichée',
    'not resolved in viewport':
        'non résolue dans la vue',
    ' · four source LINEs; closed WCS contour':
        ' · quatre LINE source ; contour WCS fermé',
    'no approximate label or note':
        'aucune étiquette ou note proche',
    'source tag {0} #{1} · {2}':
        'étiquette source {0} #{1} · {2}',
    '{0} undecided geometries: beams {1}, vertical elements {2}, label-free wall candidates {3}; in two lists {4}; also decided elsewhere {5}':
        '{0} géométries indécises : poutres {1}, éléments verticaux {2}, candidats voiles sans étiquette {3} ; dans deux listes {4} ; décidées ailleurs {5}',
    'Competing hypotheses':
        'Hypothèses concurrentes',
    'Beam uncertainty rate':
        "Taux d'incertitude des poutres",
    'Vertical uncertainty rate':
        "Taux d'incertitude des éléments verticaux",
    'Uncertain inventory':
        'Inventaire des incertitudes',
    'Each record needs human review; none is a verified member or a decided non-member':
        "Chaque enregistrement exige un contrôle humain ; aucun n'est un élément vérifié ni un non-élément décidé",
    'One record per source geometry across every result list':
        'Un enregistrement par géométrie source sur toutes les listes de résultats',
    'Report keys':
        'Clés du rapport',
    # Finding codes that reached the results table untranslated (Beta 3 language audit).
    'Axis label not matched':
        "Étiquette d'axe non appariée",
    'Layers not recognised automatically':
        'Calques non reconnus automatiquement',
    'Whole drawing analysed as one plan':
        'Tout le dessin analysé comme un plan',
    'Beam or wall: not distinguishable':
        'Poutre ou voile : indiscernable',
    'Yes':
        'Oui',
    'No':
        'Non',
    'Conditional scale hypothesis':
        "Hypothèse d'échelle conditionnelle",
    'Unverified dimension':
        'Dimension non vérifiée',
    'Exact geometry':
        'Géométrie exacte',
    'Not enough free disk space. Free some space or choose another drive, then export again.':
        "Espace disque insuffisant. Libérez de l'espace ou choisissez un autre lecteur, puis exportez à nouveau.",
    'No permission to write in this folder. Choose a folder you own, e.g. Documents.':
        "Pas d'autorisation d'écriture dans ce dossier. Choisissez un dossier qui vous appartient, par ex. Documents.",
    'The folder does not exist or is not reachable. Choose another folder.':
        "Le dossier n'existe pas ou n'est pas accessible. Choisissez un autre dossier.",
    'The file could not be written.':
        "Le fichier n'a pas pu être écrit.",
    'Nothing else was changed; an existing file with this name was kept.':
        "Rien d'autre n'a été modifié ; un fichier existant portant ce nom a été conservé.",
    'Choose a .dxf or .dwg file. Other formats (PDF, images, text) cannot be analysed; save the plan as DXF in your CAD program first.':
        "Choisissez un fichier .dxf ou .dwg. Les autres formats (PDF, images, texte) ne peuvent pas être analysés ; enregistrez d'abord le plan en DXF dans votre logiciel de CAO.",
    'The file is empty (0 bytes). It may still be copying or downloading; wait until it is complete, or save it again in your CAD program.':
        'Le fichier est vide (0 octet). Il est peut-être encore en cours de copie ou de téléchargement ; attendez la fin, ou enregistrez-le à nouveau dans votre logiciel de CAO.',
    'The file is empty (0 bytes).':
        'Le fichier est vide (0 octet).',
    'Unit ambiguous':
        'Unité ambiguë',
    'Calibration invalid':
        'Étalonnage invalide',
    'unrecognized':
        'non reconnu',
    'unitless':
        'sans unité',
    'inches':
        'pouces',
    'feet':
        'pieds',
    'miles':
        'milles',
    'unsupported code':
        'code non pris en charge',
    'unset':
        'non défini',
    'European drawings (also the sample plans demo_IT, demo_ES and demo_SV): choose Analysis → Design code → EN 1998-1 before analysing; European beam labels and wall layer names are recognised only under that profile.':
        "Dessins européens (y compris les plans d'exemple demo_IT, demo_ES et demo_SV) : avant l'analyse, choisissez Analyse → Règlement de calcul → EN 1998-1 ; les étiquettes de poutres et les noms de calques de voiles européens ne sont reconnus qu'avec ce profil.",
}
