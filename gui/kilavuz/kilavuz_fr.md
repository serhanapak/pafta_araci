# Guide d'utilisation de SCA

> **Veuillez charger uniquement le plan de coffrage en béton armé d'un seul niveau. Le chargement de plans d'architecture, de coupes, de détails de ferraillage ou de feuilles mixtes peut entraîner des résultats d'analyse erronés.** La préparation du plan comme fichier DWG/DXF séparé dans AutoCAD (WBLOCK) relève de l'utilisateur.

SCA (Structural CAD Analyzer) trouve des **poteaux**, des **voiles** et des **poutres** candidats dans les plans de coffrage d'étage en béton armé (DXF/DWG). Il lit la géométrie et les textes de la planche.

Les résultats sont des **candidats**. Ne les utilisez pas pour le calcul, les métrés ou une décision réglementaire avant qu'un ingénieur les ait vérifiés.

## Sommaire

1. Ce que le programme fait et ne fait pas
2. Démarrage rapide
3. Disposition de la fenêtre
4. Ouvrir un dessin
5. Choisir la zone d'analyse
6. Unité et échelle
7. Calques
8. Analyse et résultats
9. Signification des classes
10. Profil réglementaire
11. Export
12. Clavier et souris
13. Situations fréquentes
14. Ligne de commande
15. Confidentialité et sécurité

## 1. Ce que le programme fait et ne fait pas

**Il fait**
- Trouver les sections de poteaux (rectangles, cercles et sections composées en L/T/U) sur le plan d'étage choisi et mesurer leurs petit et grand côtés.
- Séparer les éléments verticaux en **poteaux candidats** et **types de voile candidats**. La séparation repose sur le rapport grand côté / petit côté et sur les étiquettes de la planche (S1, P3, SW2, PB…).
- Trouver les paires de lignes de poutres et associer les étiquettes de poutres (p. ex. K101 25/60) et leurs largeurs.
- Lire les axes et leurs étiquettes. Si la source n'a pas d'axes, il les estime à partir des centres des poteaux.
- Contrôler l'unité du dessin (mm / cm / m) à partir des dimensions des sections et des étiquettes de poteaux.
- Fournir le résultat dans un DXF séparé (dessin annoté) et dans un tableau CSV.

**Il ne fait pas**
- Modifier **jamais** le DWG/DXF source. Chaque sortie est un fichier séparé.
- De calcul de structure, de vérification des armatures ni de décision de conformité réglementaire.
- Compter les plans d'architecture, coupes, détails et tableaux comme plans d'étage. Il avertit à la place.
- Indiquer dans la liste des contours d'extrémité si une poutre touche un voile : cette liste ne parcourt que les calques du rôle **poteau**, pas ceux des voiles. L'absence d'un voile n'y signifie pas l'absence de contact. Un contact est une observation géométrique, pas un appui vérifié.
- Proposer une échelle à partir des textes situés dans des blocs. Sur ces plans, choisissez l'unité à la main ou étalonnez.
- Mesurer correctement avec une seule échelle un plan mixte (plans et détails à des échelles différentes) : si la proposition d'échelle voit des échelles contradictoires, elle s'arrête. Limitez la zone d'analyse à un seul plan d'étage.

## 2. Démarrage rapide

1. **Fichier → Ouvrir DXF / DWG…** (Ctrl+O), ou glissez le fichier sur la fenêtre.
2. Si la planche contient plusieurs plans d'étage, choisissez-en un dans la **liste des plans** de la barre d'outils. S'il n'y a pas de liste, utilisez **1 · Choisir la zone** et tracez un rectangle autour d'un plan d'étage.
3. Appuyez sur **2 · Analyser la zone**.
4. Lisez d'abord la ligne **Résumé** du panneau des résultats. Un double-clic sur une ligne de résultat zoome sur l'élément.
5. Enregistrez le résultat avec **Fichier → Exporter la liste des éléments (CSV)…** ou **Exporter le DXF d'analyse…**.

## 3. Disposition de la fenêtre

- **Centre :** le dessin. La molette zoome sous le pointeur ; faire glisser avec le bouton du milieu déplace la vue.
- **À gauche : Calques source**
  - *Calques d'entrée de l'analyse*, en haut, fixe le calque utilisé pour chaque rôle (Poteaux, Poutres, Voiles, Axes). *Automatique* suffit pour la plupart des planches.
  - L'arbre des calques en dessous ne change **que la visibilité** ; il n'a pas d'effet sur l'analyse.
  - Un clic droit sur un calque propose *Afficher seulement ce calque* (comme LAYISO dans AutoCAD).
- **À droite : Propriétés :** détails de l'objet ou du résultat sélectionné.
- **En bas : Résultats de l'analyse :** résumé, liste des éléments, constats. Ctrl+F cherche dans les résultats.
- **Barre d'état :** coordonnées du pointeur (unités brutes du dessin), état de l'unité, zone choisie, fichier ouvert. Pendant la lecture ou l'analyse d'un dessin, la progression et le temps écoulé remplacent les coordonnées ; pendant une analyse, le bouton **Annuler l'analyse** apparaît à côté. Les messages courts (étape suivante, résultat d'export) s'y affichent aussi.
- **Affichage → Thème :** couleurs de la fenêtre *Suivre le système*, *Clair* ou *Sombre* ; le choix est enregistré. Le fond de la zone de dessin est un choix distinct : **Affichage → Zone de travail →** *Clair* ou *Sombre*.
- **Premier démarrage :** le *Démarrage rapide* s'affiche une fois au premier lancement ; ensuite il se trouve dans le menu *Aide*.

## 4. Ouvrir un dessin

- Le **DXF** est lu directement.
- Le **DWG** est converti en DXF temporaire par le lecteur ACadSharp fourni. Rien n'est écrit dans le DWG source. Si le lecteur manque, le programme le signale ; enregistrez le DWG en DXF dans AutoCAD et ouvrez ce fichier.
- **Fichier → Fichiers récents** garde les huit derniers fichiers.
- **Affichage → Informations sur le dessin…** indique le nombre de calques, les types d'objets et l'en-tête d'unité ($INSUNITS).

## 5. Choisir la zone d'analyse

Une planche contient en général plusieurs plans d'étage, coupes, détails et tableaux. Le programme n'analyse que les objets **dans la zone choisie**. Les objets qui coupent le bord de la zone sont laissés de côté.

- **Liste des plans :** si des titres comme « … KAT KALIP PLANI » et les poteaux au-dessus sont trouvés, les plans sont listés dans la barre d'outils. En choisir un marque son cadre. Vérifiez avant l'analyse que le cadre couvre tout le plan.
- **1 · Choisir la zone :** tracez un rectangle dans le dessin. Échap annule.
- **Tout le dessin = un plan :** si le fichier ne contient qu'un plan d'étage, tout le dessin est analysé sans zone.

Sans zone choisie et sans déclaration de plan unique, le programme ne donne aucune dimension physique. Sur une planche mixte, des coupes et des détails pourraient sinon être comptés comme poteaux.

## 6. Unité et échelle

La liste **Unité** de la barre d'outils :

- **Auto (sûr) :** l'unité est tirée de l'en-tête DXF et des sections mesurées. S'ils se contredisent, ou si les indices ne suffisent pas, l'analyse s'arrête et indique ce qu'elle a trouvé.
- **mm / cm / m :** vous choisissez l'unité. Les résultats l'indiquent comme *hypothèse de l'utilisateur*.

**Échelle papier (p. ex. 1/50, mètres papier) :** certaines planches sont dessinées en mètres sur le papier ; à 1/50 un poteau de 30 cm mesure alors 0,006 unité. Dans ce cas le programme lit les étiquettes de poteaux (p. ex. S1 30/60) et propose une échelle. Acceptez-la **seulement si elle correspond à l'échelle du cartouche**.

**Étalonner :** choisissez deux points dont vous connaissez la distance et saisissez la longueur réelle. L'accrochage aux extrémités et aux milieux est disponible. L'étalonnage ne vaut que pour la zone choisie et est enregistré avec l'empreinte du fichier (SHA-256). **Effacer l'étalonnage** supprime l'échelle active.

## 7. Calques

Le programme cherche les calques des poteaux, poutres, voiles et axes d'après leurs noms et leur contenu (KOLON, COLUMN, POTEAU, PERDE, WALL, VOILE, KIRIS, BEAM, POUTRE, AXE…).

Si le choix automatique est faux, choisissez le bon calque sous *Calques d'entrée de l'analyse* dans le panneau de gauche. Le choix sert à l'analyse suivante.

Certaines planches Sta4CAD nomment les calques d'après le numéro de plume (PENC1, PENC2…). Sur ces planches, le programme trouve les poteaux à partir de rectangles de LINE et de points de repère, et prend comme calque des poutres celui qui porte les étiquettes de poutres.

## 8. Analyse et résultats

**2 · Analyser la zone** lance l'analyse en arrière-plan. Si elle dure longtemps, **Annuler l'analyse** (bouton de la barre d'état, ou Analyse → Annuler l'analyse) l'arrête à un point sûr.

Dans le panneau des résultats :
- **Résumé :** nombres de poteaux candidats, de types de voile candidats, de cas limites, d'éléments incertains et de poutres ; état de l'unité et de l'échelle.
- **Liste des éléments :** pour chaque élément l'étiquette, la section (petit × grand), le rapport, la classe et le motif. Un double-clic sur une ligne mène à l'élément.
- **Incertain suivant ▶ / ◀ Incertain précédent** (F3 / Shift+F3) : parcourt un à un les éléments incertains et les cas limites et zoome sur chacun. Suivez cet ordre pour la vérification manuelle.
- **Colonne Contrôle :** clic droit sur une ligne, ou Ctrl+1 / Ctrl+2, pour marquer le résultat **correct (✓)** ou **faux (✗)** ; Ctrl+0 efface la marque. Les marques sont enregistrées sur cet ordinateur sous l'empreinte du dessin (SHA-256) et réapparaissent quand le même dessin est analysé à nouveau. Ni le nom du fichier ni le contenu du dessin ne sont enregistrés.
- **Constats :** avertissements comme un conflit d'unité, une étiquette non associée ou des objets dessinés l'un sur l'autre.
- **Superpositions :** les résultats des poteaux, voiles, poutres et axes s'affichent ou se masquent séparément. *Affichage → Atténuer le dessin source derrière les résultats* met les résultats en avant.

## 9. Signification des classes

| Classe | Signification |
|---|---|
| Poteau candidat | Le rapport de la section reste dans la limite des poteaux ; une étiquette ou la géométrie appuie un poteau. |
| Type de voile candidat | Le rapport dépasse la limite des voiles (≥ 6 selon TBDY 2018), ou il existe une étiquette ou un détail de voile. |
| Vérification du contour requise | Le rapport est très proche de la limite ou les indices se contredisent ; vérifiez à la main. |
| Incertain | La géométrie n'a pas pu être vérifiée comme section fermée, ou les indices sont insuffisants. |

Pour les poutres :
- **Étiquette du dessin source associée :** une étiquette de poutre a été trouvée seule sur le même calque et dans la bande de la poutre.
- **Géométrie de lignes appariées :** une paire de lignes parallèles a été trouvée, mais sans étiquette.

La colonne **motif** de chaque ligne indique sur quels indices repose la décision.

## 10. Profil réglementaire

À choisir dans **Analyse → Règlement de calcul**. Il s'applique à l'analyse suivante.

**Dessins européens** (y compris les plans d'exemple `demo_IT.dxf`, `demo_ES.dxf` et `demo_SV.dxf`) : choisissez ici **EN 1998-1** avant l'analyse. Les étiquettes de poutres européennes (familles T, V et B) et les noms de calques de voiles (p. ex. BETONGVAGG, Stahlbetonwand, MURO + HA) ne sont reconnus qu'avec ce profil ; avec le profil par défaut, un tel dessin peut n'afficher aucune poutre appariée.

- **TBDY 2018 (Règlement parasismique turc des bâtiments, 2018)**, par défaut. Définition du voile : grand côté / épaisseur **au moins 6** (7.6.1.2). Un rapport d'exactement 6,0 est un type de voile candidat. Présélection des poteaux : petit côté 300 mm, diamètre des poteaux circulaires 350 mm (7.3.1.1).
- **EN 1998-1:2004 (Eurocode 8, expérimental).** Voile : lw/bw **supérieur à 4** (5.1.2). Présélection de section des poteaux DCH 250 mm (5.5.1.2.2). Pas encore validé sur des planches européennes.
  Le nom *Eurocode* varie selon la langue ; chaque pays publie la même norme par son organisme national : NF EN 1998-1 (France, « Eurocode 8 »), DIN EN 1998-1 (Allemagne), UNI EN 1998-1 (Italie, « Eurocodice 8 »), UNE-EN 1998-1 (Espagne, « Eurocódigo 8 »), SS-EN 1998-1 (Suède, « Eurokod 8 »), TS EN 1998-1 (Turquie). Les valeurs des Annexes nationales (AN) ne sont pas utilisées par ce programme.

Les présélections des dimensions de poteaux *ne sont pas des constats de non-conformité*. La classe physique de l'élément et sa ductilité ne peuvent pas être connues à partir de la planche.

## 11. Export

- **Exporter le DXF d'analyse… :** le dessin source avec les résultats marqués sur des calques séparés au-dessus. Le fichier source n'est pas écrasé.
- **Exporter la liste des éléments (CSV)… :** une ligne par élément. Les en-têtes de colonnes sont dans la langue de l'interface. S'ouvre dans Excel, LibreOffice ou Numbers.
- **Exporter les marques de contrôle (JSON)… :** les résultats marqués corrects ou faux dans ce dessin, avec les détails de leur ligne. Aucun nom de fichier n'est écrit ; le dessin est identifié par son empreinte (SHA-256). Sert à mesurer la précision du programme.
- **Écrire les axes estimés dans le DXF (AKS_TAHMIN) :** si la source n'a pas d'axes, ajoute sur un calque séparé les axes estimés à partir des centres des poteaux.

## 12. Clavier et souris

| Touche | Action |
|---|---|
| Ctrl+O | Ouvrir un dessin |
| F | Ajuster le dessin |
| + / − | Zoom avant / arrière |
| Molette | Zoomer sous le pointeur |
| Glisser avec le bouton du milieu | Déplacer la vue |
| Échap | Annuler l'interaction en cours (choix de zone, étalonnage) |
| Ctrl+F | Rechercher dans les résultats |
| Double-clic sur une ligne | Zoomer sur l'élément |
| F3 / Shift+F3 | Élément incertain suivant / précédent |
| Ctrl+1 / Ctrl+2 / Ctrl+0 | Marquer le résultat choisi correct / faux, effacer la marque |
| F1 | Ce guide |
| Ctrl+Q | Quitter |

## 13. Situations fréquentes

**« L'unité n'a pas pu être déterminée »**
L'en-tête DXF et les dimensions des sections se contredisent. Vérifiez l'échelle du cartouche, puis choisissez l'unité à la main ou étalonnez.

**Beaucoup trop de poteaux**
La zone contient sans doute aussi une coupe, un détail ou un tableau des poteaux. Réduisez la zone au seul plan d'étage.

**Aucune poutre trouvée**
Le calque des poutres n'a peut-être pas été trouvé automatiquement. Choisissez le bon calque pour *Poutres* dans le panneau de gauche.

**Voiles dessinés en lignes simples**
Une ligne simple ne vérifie pas l'épaisseur d'un voile. Ces enregistrements restent incertains et ne sont pas comptés comme voiles.

**La planche est une planche de détails ou de tableaux**
Si le programme le reconnaît d'après les titres, il avertit. SCA analyse les plans de coffrage d'étage.

**Un DWG ne s'ouvre pas**
Enregistrez le DWG en DXF (2013 ou plus récent) dans AutoCAD et ouvrez ce fichier.

## 14. Ligne de commande

L'analyse fonctionne aussi sans le programme de bureau :

```
pafta-gui --dil fr                                   # ouvrir l'interface dans une langue donnée
pafta-temizle plan.dxf resultat.dxf --tek-plan       # fichier avec un seul plan
pafta-temizle planche.dxf resultat.dxf --bolge X1 Y1 X2 Y2 --birim cm
pafta-temizle planche.dwg resultat.dxf --dwg-okuyucu acadsharp --tek-plan
pafta-temizle plan.dxf resultat.dxf --tek-plan --yonetmelik EN1998-1 --json
pafta-temizle plan.dxf resultat.dxf --tek-plan --etiket-olcegi
```

`--bolge` est la zone d'analyse en coordonnées générales. `--etiket-olcegi` accepte l'échelle lue dans les étiquettes de poteaux. `--json` écrit le rapport en JSON.

La variable d'environnement `SCA_MOTOR_DILI` choisit la langue des messages de l'analyse : tr, en, de, fr, it, es, sv.

## 15. Confidentialité et sécurité

- Les dessins ne sont **envoyés** nulle part depuis votre ordinateur. Aucune connexion Internet n'est nécessaire.
- Le fichier source est ouvert en lecture seule. Son empreinte peut être comparée avant et après l'analyse.
- Les réglages (langue, fichiers récents, disposition de la fenêtre) sont enregistrés sur cet ordinateur seulement.
- En cas d'erreur inattendue ou de plantage, les détails sont écrits dans un **journal d'erreurs** local (**Aide → Ouvrir le dossier du journal d'erreurs**). Le chemin et le nom du dessin sont remplacés par `<drawing>`, le dossier utilisateur par `~` ; rien n'est envoyé. Vous pouvez joindre ce fichier à un rapport d'erreur.
