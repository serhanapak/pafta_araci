# SCA Benutzerhandbuch

> **Bitte laden Sie nur den Stahlbeton-Schalplan eines einzelnen Geschosses hoch. Das Hochladen von Architekturplänen, Schnitten, Bewehrungsdetails oder gemischten Blättern kann zu fehlerhaften Analyseergebnissen führen.** Die Vorbereitung des Plans als eigene DWG/DXF-Datei in AutoCAD (WBLOCK) liegt in der Verantwortung des Benutzers.

SCA (Structural CAD Analyzer) findet **Stützen**, **Wände** und **Balken** als Kandidaten in Schalplänen von Stahlbetongeschossen (DXF/DWG). Es liest die Geometrie und die Texte auf dem Plan.

Die Ergebnisse sind **Kandidaten**. Verwenden Sie sie erst für Bemessung, Mengen oder Normentscheidungen, wenn ein Ingenieur sie geprüft hat.

## Inhalt

1. Was das Programm tut und was nicht
2. Schnellstart
3. Fensteraufbau
4. Zeichnung öffnen
5. Analysebereich wählen
6. Einheit und Maßstab
7. Layer
8. Analyse und Ergebnisse
9. Bedeutung der Klassen
10. Normprofil
11. Export
12. Tastatur und Maus
13. Häufige Situationen
14. Kommandozeile
15. Datenschutz und Sicherheit

## 1. Was das Programm tut und was nicht

**Es tut**
- Stützenquerschnitte (Rechtecke, Kreise und zusammengesetzte L/T/U-Querschnitte) im gewählten Grundriss finden und ihre kurze und lange Seite messen.
- Vertikale Bauteile in **Stützenkandidaten** und **Wandtypkandidaten** trennen. Die Trennung beruht auf dem Verhältnis lange Seite / kurze Seite und auf den Beschriftungen im Plan (S1, P3, SW2, PB…).
- Balken-Linienpaare finden und Balkenbeschriftungen (z. B. K101 25/60) mit ihren Breiten zuordnen.
- Achsen und Achsbeschriftungen lesen. Hat die Quelle keine Achsen, schätzt es Achsen aus den Stützenmitten.
- Die Zeichnungseinheit (mm / cm / m) anhand der Querschnittsmaße und Stützenbeschriftungen prüfen.
- Das Ergebnis als eigene DXF (markierte Zeichnung) und als CSV-Tabelle ausgeben.

**Es tut nicht**
- Die Quell-DWG/DXF **jemals ändern**. Jede Ausgabe ist eine eigene Datei.
- Statische Berechnungen, Bewehrungsnachweise oder Entscheidungen zur Normkonformität.
- Architekturpläne, Schnitte, Details und Tabellen als Grundrisse zählen. Es warnt stattdessen.
- In der Endkonturliste anzeigen, ob ein Balkenende eine Wand berührt: Die Liste durchsucht nur die Layer der Rolle **Stütze**, nicht die Wand-Layer. Fehlt dort eine Wand, heißt das nicht, dass kein Kontakt besteht. Ein Kontakt ist eine geometrische Beobachtung, kein nachgewiesenes Auflager.
- Aus Beschriftungen innerhalb von Blöcken einen Maßstab vorschlagen. Wählen Sie bei solchen Plänen die Einheit von Hand oder kalibrieren Sie.
- Einen gemischten Plan (Grundrisse und Details in verschiedenen Maßstäben) mit einem Maßstab richtig messen: Sieht der Maßstabsvorschlag widersprüchliche Maßstäbe, hält er an. Begrenzen Sie den Analysebereich auf einen Grundriss.

## 2. Schnellstart

1. **Datei → DXF / DWG öffnen…** (Strg+O), oder die Datei auf das Fenster ziehen.
2. Enthält der Plan mehrere Grundrisse, einen davon in der **Planliste** der Werkzeugleiste wählen. Gibt es keine Liste, mit **1 · Bereich wählen** ein Rechteck um einen Grundriss ziehen.
3. **2 · Bereich analysieren** drücken.
4. Zuerst die **Zusammenfassung** im Ergebnisbereich lesen. Ein Doppelklick auf eine Ergebniszeile zoomt zu diesem Bauteil.
5. Das Ergebnis mit **Datei → Bauteilliste exportieren (CSV)…** oder **Analyse-DXF exportieren…** speichern.

## 3. Fensteraufbau

- **Mitte:** die Zeichnung. Das Mausrad zoomt am Zeiger; Ziehen mit der mittleren Taste verschiebt.
- **Links: Quelllayer**
  - *Layer für die Analyse* oben legt fest, welchen Layer jede Rolle verwendet (Stützen, Balken, Wände, Achsen). *Automatisch* genügt bei den meisten Plänen.
  - Der Layerbaum darunter ändert **nur die Sichtbarkeit**; er beeinflusst die Analyse nicht.
  - Rechtsklick auf einen Layer bietet *Nur diesen Layer anzeigen* (wie LAYISO in AutoCAD).
- **Rechts: Eigenschaften:** Details zum gewählten Objekt oder Ergebnis.
- **Unten: Analyseergebnisse:** Zusammenfassung, Bauteilliste, Befunde. Strg+F durchsucht die Ergebnisse.
- **Statusleiste:** Zeigerkoordinaten (rohe Zeichnungseinheiten), Einheitenstatus, gewählter Bereich, offene Datei. Während eine Zeichnung gelesen oder analysiert wird, stehen an der Stelle der Koordinaten Fortschritt und verstrichene Zeit; während einer Analyse erscheint daneben die Schaltfläche **Analyse abbrechen**. Auch kurze Meldungen (nächster Schritt, Exportergebnis) erscheinen dort.
- **Ansicht → Design:** Fensterfarben *System folgen*, *Hell* oder *Dunkel*; die Wahl wird gespeichert. Der Hintergrund des Zeichenbereichs ist eine eigene Wahl: **Ansicht → Arbeitsfläche →** *Hell* oder *Dunkel*.
- **Erster Start:** Beim ersten Öffnen wird der *Schnellstart* einmal gezeigt; danach steht er im Menü *Hilfe*.

## 4. Zeichnung öffnen

- **DXF** wird direkt gelesen.
- **DWG** wird vom mitgelieferten ACadSharp-Leser in eine temporäre DXF umgewandelt. In die Quell-DWG wird nichts geschrieben. Fehlt der Leser, meldet das Programm es; speichern Sie die DWG in AutoCAD als DXF und öffnen Sie diese.
- **Datei → Zuletzt geöffnet** merkt sich die letzten acht Dateien.
- **Ansicht → Zeichnungsinformationen…** zeigt die Zahl der Layer, die Objekttypen und den Einheiten-Header ($INSUNITS).

## 5. Analysebereich wählen

Ein Plan enthält meist mehrere Grundrisse, Schnitte, Details und Tabellen. Das Programm analysiert nur die Objekte **im gewählten Bereich**. Objekte, die den Bereichsrand schneiden, bleiben außen vor.

- **Planliste:** Werden Titel wie „… KAT KALIP PLANI“ und die Stützen darüber gefunden, erscheinen die Grundrisse in der Werkzeugleiste. Die Wahl eines Eintrags markiert seinen Rahmen. Prüfen Sie vor der Analyse, dass der Rahmen den ganzen Grundriss umfasst.
- **1 · Bereich wählen:** ein Rechteck in der Zeichnung ziehen. Esc bricht ab.
- **Gesamte Zeichnung = ein Grundriss:** Enthält die Datei nur einen Grundriss, wird die ganze Zeichnung ohne Bereich analysiert.

Ohne gewählten Bereich und ohne Kennzeichnung als ein Grundriss gibt das Programm keine physischen Maße aus. Auf einem gemischten Plan würden sonst Schnitte und Details als Stützen gezählt.

## 6. Einheit und Maßstab

Das Feld **Einheit** in der Werkzeugleiste:

- **Automatisch (sicher):** Die Einheit ergibt sich aus dem DXF-Header und den gemessenen Querschnitten. Widersprechen sie sich oder reichen die Hinweise nicht, stoppt die Analyse und nennt, was sie gefunden hat.
- **mm / cm / m:** Sie wählen die Einheit. Die Ergebnisse weisen sie als *Annahme des Benutzers* aus.

**Papiermaßstab (z. B. 1/50, Papiermeter):** Manche Pläne sind auf dem Papier in Metern gezeichnet; bei 1/50 misst eine 30-cm-Stütze dann 0,006 Einheiten. In diesem Fall liest das Programm die Stützenbeschriftungen (z. B. S1 30/60) und schlägt einen Maßstab vor. Nehmen Sie ihn **nur an, wenn er zum Maßstab im Schriftfeld passt**.

**Kalibrieren:** zwei Punkte mit bekanntem Abstand wählen und die wahre Länge eingeben. Fang auf Endpunkt und Mittelpunkt ist möglich. Die Kalibrierung gilt nur für den gewählten Bereich und wird mit dem Fingerabdruck der Datei (SHA-256) gespeichert. **Kalibrierung löschen** entfernt den aktiven Maßstab.

## 7. Layer

Das Programm sucht die Layer für Stützen, Balken, Wände und Achsen anhand von Namen und Inhalt (KOLON, COLUMN, STUTZE, PERDE, WALL, KIRIS, BEAM, BALKEN, AKS, ACHSE…).

Ist die automatische Wahl falsch, wählen Sie den richtigen Layer unter *Layer für die Analyse* im linken Bereich. Die Wahl gilt für die nächste Analyse.

Manche Sta4CAD-Pläne benennen Layer nach Stiftnummer (PENC1, PENC2…). Dort findet das Programm Stützen aus LINE-Rechtecken und Markierungspunkten und nimmt als Balkenlayer den Layer, der die Balkenbeschriftungen trägt.

## 8. Analyse und Ergebnisse

**2 · Bereich analysieren** führt die Analyse im Hintergrund aus. Dauert sie lange, hält **Analyse abbrechen** (Schaltfläche in der Statusleiste oder Analyse → Analyse abbrechen) sie an einem sicheren Punkt an.

Im Ergebnisbereich:
- **Zusammenfassung:** Zahl der Stützenkandidaten, Wandtypkandidaten, Grenzfälle, unklaren Einträge und Balken; Status von Einheit und Maßstab.
- **Bauteilliste:** je Bauteil Beschriftung, Querschnitt (kurz × lang), Verhältnis, Klasse und Begründung. Doppelklick auf eine Zeile springt zum Bauteil.
- **Nächster unklarer ▶ / ◀ Vorheriger unklarer** (F3 / Shift+F3): geht der Reihe nach durch die unklaren Einträge und Grenzfälle und zoomt jeweils dorthin. Für die Prüfung von Hand dieser Reihenfolge folgen.
- **Spalte Prüfung:** Rechtsklick auf eine Zeile oder Strg+1 / Strg+2 markiert das Ergebnis als **richtig (✓)** oder **falsch (✗)**; Strg+0 entfernt die Marke. Die Marken werden auf diesem Rechner unter dem Fingerabdruck der Zeichnung (SHA-256) gespeichert und erscheinen wieder, wenn dieselbe Zeichnung erneut analysiert wird. Dateiname und Zeichnungsinhalt werden nicht gespeichert.
- **Befunde:** Warnungen wie Einheitenkonflikt, nicht zugeordnete Beschriftung oder übereinander gezeichnete Objekte.
- **Überlagerungen:** Ergebnisse für Stützen, Wände, Balken und Achsen lassen sich einzeln ein- und ausblenden. *Ansicht → Quellzeichnung hinter den Ergebnissen abblenden* hebt die Ergebnisse hervor.

## 9. Bedeutung der Klassen

| Klasse | Bedeutung |
|---|---|
| Stützenkandidat | Das Querschnittsverhältnis liegt innerhalb der Stützengrenze; Beschriftung oder Geometrie stützen eine Stütze. |
| Wandtypkandidat | Das Verhältnis überschreitet die Wandgrenze (≥ 6 nach TBDY 2018), oder es gibt eine Wandbeschriftung bzw. ein Wanddetail. |
| Grenzfallprüfung erforderlich | Das Verhältnis liegt sehr nahe an der Grenze oder die Hinweise widersprechen sich; von Hand prüfen. |
| Unklar | Die Geometrie konnte nicht als geschlossener Querschnitt bestätigt werden, oder die Hinweise reichen nicht. |

Für Balken:
- **Beschriftung der Quellzeichnung zugeordnet:** eine Balkenbeschriftung wurde eindeutig auf demselben Layer und im Streifen des Balkens gefunden.
- **Geometrie aus Linienpaar:** ein paralleles Linienpaar wurde gefunden, aber keine Beschriftung.

Die Spalte **Begründung** jeder Zeile nennt, auf welchen Hinweisen die Entscheidung beruht.

## 10. Normprofil

Auswahl unter **Analyse → Bemessungsnorm**. Gilt für die nächste Analyse.

**Europäische Zeichnungen** (auch die Beispielpläne `demo_IT.dxf`, `demo_ES.dxf` und `demo_SV.dxf`): hier vor der Analyse **EN 1998-1** wählen. Europäische Balkenbeschriftungen (Familien T, V und B) und Wand-Layernamen (z. B. BETONGVAGG, Stahlbetonwand, MURO + HA) werden nur in diesem Profil erkannt; mit der Voreinstellung zeigt eine solche Zeichnung unter Umständen keine Balkenpaare.

- **TBDY 2018 (Türkische Erdbebenvorschrift für Gebäude, 2018)**, Voreinstellung. Wanddefinition: lange Seite / Dicke **mindestens 6** (7.6.1.2). Ein Verhältnis von genau 6,0 ist ein Wandtypkandidat. Stützen-Vorprüfung: kurze Seite 300 mm, Durchmesser runder Stützen 350 mm (7.3.1.1).
- **EN 1998-1:2004 (Eurocode 8, experimentell).** Wand: lw/bw **größer als 4** (5.1.2). Querschnitts-Vorprüfung für DCH-Stützen 250 mm (5.5.1.2.2). Noch nicht an europäischen Plänen validiert.
  Der Name *Eurocode* hängt von der Sprache ab; jedes Land gibt dieselbe Norm über seine Normungsorganisation heraus: DIN EN 1998-1 (Deutschland, „Eurocode 8“), NF EN 1998-1 (Frankreich), UNI EN 1998-1 (Italien, „Eurocodice 8“), UNE-EN 1998-1 (Spanien, „Eurocódigo 8“), SS-EN 1998-1 (Schweden, „Eurokod 8“), TS EN 1998-1 (Türkei). Werte aus Nationalen Anhängen (NA) verwendet dieses Programm nicht.

Die Vorprüfungen der Stützenmaße sind *keine Feststellung einer Nichteinhaltung*. Physische Bauteilklasse und Duktilität lassen sich dem Plan nicht entnehmen.

## 11. Export

- **Analyse-DXF exportieren…:** die Quellzeichnung mit den Ergebnissen auf eigenen Layern darüber. Die Quelldatei wird nicht überschrieben.
- **Bauteilliste exportieren (CSV)…:** eine Zeile je Bauteil. Die Spaltenköpfe sind in der Sprache der Oberfläche. Öffnet sich in Excel, LibreOffice oder Numbers.
- **Prüfmarken exportieren (JSON)…:** die in dieser Zeichnung als richtig oder falsch markierten Ergebnisse mit ihren Zeilenangaben. Kein Dateiname wird geschrieben; die Zeichnung wird über ihren Fingerabdruck (SHA-256) erkannt. Dient zur Messung der Genauigkeit.
- **Geschätzte Achsen in DXF schreiben (AKS_TAHMIN):** Hat die Quelle keine Achsen, werden die aus Stützenmitten geschätzten Achsen auf einem eigenen Layer ergänzt.

## 12. Tastatur und Maus

| Taste | Aktion |
|---|---|
| Strg+O | Zeichnung öffnen |
| F | Zeichnung einpassen |
| + / − | Vergrößern / verkleinern |
| Mausrad | Am Zeiger zoomen |
| Ziehen mit mittlerer Taste | Verschieben |
| Esc | Aktuelle Interaktion abbrechen (Bereichswahl, Kalibrierung) |
| Strg+F | Ergebnisse durchsuchen |
| Doppelklick auf eine Zeile | Zum Bauteil zoomen |
| F3 / Shift+F3 | Nächster / vorheriger unklarer Eintrag |
| Strg+1 / Strg+2 / Strg+0 | Gewähltes Ergebnis richtig / falsch markieren, Marke entfernen |
| F1 | Dieses Handbuch |
| Strg+Q | Beenden |

## 13. Häufige Situationen

**„Einheit konnte nicht bestimmt werden“**
DXF-Header und Querschnittsmaße widersprechen sich. Prüfen Sie den Maßstab im Schriftfeld, dann die Einheit von Hand wählen oder kalibrieren.

**Viel zu viele Stützen**
Der Bereich enthält wohl auch einen Schnitt, ein Detail oder eine Stützentabelle. Den Bereich auf den Grundriss beschränken.

**Keine Balken gefunden**
Der Balkenlayer wurde vielleicht nicht automatisch gefunden. Im linken Bereich den richtigen Layer für *Balken* wählen.

**Wände als Einzellinien gezeichnet**
Eine Einzellinie bestätigt keine Wanddicke. Solche Einträge bleiben unklar und werden nicht als Wände gezählt.

**Der Plan ist ein Detail- oder Tabellenplan**
Erkennt das Programm das an den Titeln, warnt es. SCA analysiert Schalpläne von Geschossen.

**Eine DWG öffnet sich nicht**
Die DWG in AutoCAD als DXF (2013 oder neuer) speichern und diese öffnen.

## 14. Kommandozeile

Die Analyse läuft auch ohne das Desktopprogramm:

```
pafta-gui --dil de                                   # Oberfläche in einer bestimmten Sprache öffnen
pafta-temizle grundriss.dxf ergebnis.dxf --tek-plan  # Datei mit einem Grundriss
pafta-temizle plan.dxf ergebnis.dxf --bolge X1 Y1 X2 Y2 --birim cm
pafta-temizle plan.dwg ergebnis.dxf --dwg-okuyucu acadsharp --tek-plan
pafta-temizle grundriss.dxf ergebnis.dxf --tek-plan --yonetmelik EN1998-1 --json
pafta-temizle grundriss.dxf ergebnis.dxf --tek-plan --etiket-olcegi
```

`--bolge` ist der Analysebereich in Weltkoordinaten. `--etiket-olcegi` übernimmt den aus den Stützenbeschriftungen gelesenen Maßstab. `--json` schreibt den Bericht als JSON.

Die Umgebungsvariable `SCA_MOTOR_DILI` wählt die Sprache der Meldungen der Analyse: tr, en, de, fr, it, es, sv.

## 15. Datenschutz und Sicherheit

- Zeichnungen werden **nicht** von Ihrem Rechner gesendet. Eine Internetverbindung ist nicht nötig.
- Die Quelldatei wird nur gelesen. Ihr Fingerabdruck kann vor und nach der Analyse verglichen werden.
- Einstellungen (Sprache, zuletzt geöffnete Dateien, Fensteraufbau) werden nur auf diesem Rechner gespeichert.
- Bei einem unerwarteten Fehler oder Absturz werden die Einzelheiten in ein lokales **Fehlerprotokoll** geschrieben (**Hilfe → Fehlerprotokoll-Ordner öffnen**). Pfad und Name der Zeichnung werden durch `<drawing>`, der Benutzerordner durch `~` ersetzt; nichts wird versendet. Diese Datei kann einer Fehlermeldung beigefügt werden.
