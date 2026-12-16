# Guida all'uso di SCA

> **Caricare solo la carpenteria in cemento armato di un singolo piano. Il caricamento di piante architettoniche, sezioni, dettagli di armatura o tavole miste può causare risultati di analisi errati.** La preparazione della pianta come file DWG/DXF separato in AutoCAD (WBLOCK) è responsabilità dell'utente.

SCA (Structural CAD Analyzer) trova **pilastri**, **pareti** e **travi** candidati nelle piante di carpenteria in cemento armato (DXF/DWG). Legge la geometria e i testi della tavola.

I risultati sono **candidati**. Non usateli per il progetto, i computi o decisioni normative prima che un ingegnere li abbia controllati.

## Indice

1. Che cosa fa e che cosa non fa il programma
2. Guida rapida
3. Disposizione della finestra
4. Aprire un disegno
5. Scegliere l'area di analisi
6. Unità e scala
7. Layer
8. Analisi e risultati
9. Significato delle classi
10. Profilo normativo
11. Esportazione
12. Tastiera e mouse
13. Situazioni frequenti
14. Riga di comando
15. Riservatezza e sicurezza

## 1. Che cosa fa e che cosa non fa il programma

**Fa**
- Trova le sezioni dei pilastri (rettangoli, cerchi e sezioni composte a L/T/U) nella pianta scelta e ne misura il lato corto e il lato lungo.
- Separa gli elementi verticali in **pilastri candidati** e **tipi di parete candidati**. La separazione si basa sul rapporto lato lungo / lato corto e sulle etichette della tavola (S1, P3, SW2, PB…).
- Trova le coppie di linee delle travi e abbina le etichette delle travi (ad es. K101 25/60) e le loro larghezze.
- Legge gli assi e le loro etichette. Se la sorgente non ha assi, li stima dai centri dei pilastri.
- Controlla l'unità del disegno (mm / cm / m) con le dimensioni delle sezioni e le etichette dei pilastri.
- Fornisce il risultato in un DXF separato (disegno marcato) e in una tabella CSV.

**Non fa**
- **Mai** modifiche al DWG/DXF sorgente. Ogni uscita è un file separato.
- Calcoli strutturali, verifiche delle armature né decisioni di conformità normativa.
- Conteggi di piante architettoniche, sezioni, dettagli e tabelle come piante di piano. Invece avvisa.
- Indicare nell'elenco dei contorni di estremità se una trave tocca una parete: l'elenco esamina solo i layer del ruolo **pilastro**, non quelli delle pareti. L'assenza di una parete non significa assenza di contatto. Un contatto è un'osservazione geometrica, non un appoggio verificato.
- Proporre una scala dai testi all'interno dei blocchi. Su queste tavole scegliete l'unità a mano o calibrate.
- Misurare correttamente con una sola scala una tavola mista (piante e dettagli a scale diverse): se la proposta di scala vede scale in conflitto, si ferma. Limitate la zona di analisi a una sola pianta.

## 2. Guida rapida

1. **File → Apri DXF / DWG…** (Ctrl+O), oppure trascinate il file sulla finestra.
2. Se la tavola contiene più piante, sceglietene una nell'**elenco delle piante** della barra degli strumenti. Se l'elenco manca, usate **1 · Scegli l'area** e trascinate un rettangolo intorno a una pianta.
3. Premete **2 · Analizza l'area**.
4. Leggete prima la riga **Riepilogo** nel pannello dei risultati. Un doppio clic su una riga porta all'elemento.
5. Salvate il risultato con **File → Esporta l'elenco degli elementi (CSV)…** oppure **Esporta il DXF di analisi…**.

## 3. Disposizione della finestra

- **Centro:** il disegno. La rotella ingrandisce sotto il puntatore; trascinare con il tasto centrale sposta la vista.
- **A sinistra: Layer sorgente**
  - *Layer di ingresso dell'analisi*, in alto, stabilisce il layer usato per ogni ruolo (Pilastri, Travi, Pareti, Assi). *Automatico* basta per la maggior parte delle tavole.
  - L'albero dei layer sotto cambia **solo la visibilità**; non influisce sull'analisi.
  - Il clic destro su un layer offre *Mostra solo questo layer* (come LAYISO in AutoCAD).
- **A destra: Proprietà:** dettagli dell'oggetto o del risultato selezionato.
- **In basso: Risultati dell'analisi:** riepilogo, elenco degli elementi, rilievi. Ctrl+F cerca nei risultati.
- **Barra di stato:** coordinate del puntatore (unità grezze del disegno), stato dell'unità, area scelta, file aperto. Durante la lettura o l'analisi di un disegno, l'avanzamento e il tempo trascorso prendono il posto delle coordinate; durante un'analisi accanto compare il pulsante **Annulla l'analisi**. Vi compaiono anche i messaggi brevi (passo successivo, esito dell'esportazione).
- **Vista → Tema:** colori della finestra *Segui il sistema*, *Chiaro* o *Scuro*; la scelta viene salvata. Lo sfondo dell'area di disegno è una scelta separata: **Vista → Area di lavoro →** *Chiaro* o *Scuro*.
- **Primo avvio:** al primo avvio la *Guida rapida* viene mostrata una volta; in seguito si trova nel menu *Aiuto*.

## 4. Aprire un disegno

- Il **DXF** viene letto direttamente.
- Il **DWG** viene convertito in un DXF temporaneo dal lettore ACadSharp incluso. Nel DWG sorgente non viene scritto nulla. Se il lettore manca, il programma lo segnala; salvate il DWG come DXF in AutoCAD e aprite quel file.
- **File → File recenti** conserva gli ultimi otto file.
- **Vista → Informazioni sul disegno…** mostra il numero di layer, i tipi di oggetti e l'intestazione delle unità ($INSUNITS).

## 5. Scegliere l'area di analisi

Una tavola contiene di solito più piante, sezioni, dettagli e tabelle. Il programma analizza solo gli oggetti **dentro l'area scelta**. Gli oggetti che attraversano il bordo dell'area restano esclusi.

- **Elenco delle piante:** se vengono trovati titoli come «… KAT KALIP PLANI» e i pilastri sopra di essi, le piante compaiono nella barra degli strumenti. Sceglierne una ne marca la cornice. Prima dell'analisi controllate che la cornice copra tutta la pianta.
- **1 · Scegli l'area:** trascinate un rettangolo sul disegno. Esc annulla.
- **Tutto il disegno = una pianta:** se il file contiene una sola pianta, analizza tutto il disegno senza area.

Senza un'area scelta e senza la dichiarazione di pianta singola, il programma non fornisce dimensioni fisiche. Su una tavola mista, sezioni e dettagli verrebbero altrimenti contati come pilastri.

## 6. Unità e scala

Il campo **Unità** nella barra degli strumenti:

- **Auto (sicuro):** l'unità deriva dall'intestazione DXF e dalle sezioni misurate. Se si contraddicono, o gli indizi non bastano, l'analisi si ferma e indica cosa ha trovato.
- **mm / cm / m:** scegliete voi l'unità. I risultati la riportano come *ipotesi dell'utente*.

**Scala della carta (ad es. 1/50, metri sulla carta):** alcune tavole sono disegnate in metri sulla carta; a 1/50 un pilastro di 30 cm misura allora 0,006 unità. In questo caso il programma legge le etichette dei pilastri (ad es. S1 30/60) e propone una scala. Accettatela **solo se corrisponde alla scala del cartiglio**.

**Calibra:** scegliete due punti di cui conoscete la distanza e inserite la lunghezza reale. È disponibile l'aggancio agli estremi e ai punti medi. La calibrazione vale solo per l'area scelta ed è salvata con l'impronta del file (SHA-256). **Cancella la calibrazione** rimuove la scala attiva.

## 7. Layer

Il programma cerca i layer di pilastri, travi, pareti e assi dai nomi e dal contenuto (KOLON, COLUMN, PILASTRO, PERDE, WALL, SETTO, KIRIS, BEAM, TRAVE, ASSE…).

Se la scelta automatica è sbagliata, scegliete il layer giusto in *Layer di ingresso dell'analisi* nel pannello di sinistra. La scelta vale per l'analisi successiva.

Alcune tavole Sta4CAD danno ai layer il numero della penna (PENC1, PENC2…). Su queste tavole il programma trova i pilastri da rettangoli di LINE e punti di riferimento, e prende come layer delle travi quello che porta le etichette delle travi.

## 8. Analisi e risultati

**2 · Analizza l'area** esegue l'analisi in background. Se dura a lungo, **Annulla l'analisi** (pulsante nella barra di stato, oppure Analisi → Annulla l'analisi) la ferma in un punto sicuro.

Nel pannello dei risultati:
- **Riepilogo:** numero di pilastri candidati, tipi di parete candidati, casi al limite, elementi incerti e travi; stato di unità e scala.
- **Elenco degli elementi:** per ogni elemento etichetta, sezione (corto × lungo), rapporto, classe e motivazione. Un doppio clic su una riga porta all'elemento.
- **Incerto successivo ▶ / ◀ Incerto precedente** (F3 / Shift+F3): scorre uno alla volta gli elementi incerti e i casi al limite e ingrandisce il disegno su ciascuno. Seguite quest'ordine per il controllo manuale.
- **Colonna Controllo:** clic destro su una riga, oppure Ctrl+1 / Ctrl+2, per segnare il risultato come **corretto (✓)** o **errato (✗)**; Ctrl+0 toglie il segno. I segni sono salvati su questo computer con l'impronta del disegno (SHA-256) e ricompaiono quando lo stesso disegno viene analizzato di nuovo. Non vengono salvati né il nome del file né il contenuto del disegno.
- **Rilievi:** avvisi come un conflitto di unità, un'etichetta non abbinata o oggetti disegnati uno sull'altro.
- **Sovrapposizioni:** i risultati di pilastri, pareti, travi e assi si mostrano o nascondono separatamente. *Vista → Attenua il disegno sorgente dietro i risultati* mette in evidenza i risultati.

## 9. Significato delle classi

| Classe | Significato |
|---|---|
| Pilastro candidato | Il rapporto della sezione rientra nel limite dei pilastri; un'etichetta o la geometria sostiene un pilastro. |
| Tipo di parete candidato | Il rapporto supera il limite delle pareti (≥ 6 secondo TBDY 2018), oppure c'è un'etichetta o un dettaglio di parete. |
| Verifica del contorno richiesta | Il rapporto è molto vicino al limite o gli indizi si contraddicono; controllate a mano. |
| Incerto | La geometria non è stata verificata come sezione chiusa, oppure gli indizi non bastano. |

Per le travi:
- **Etichetta del disegno sorgente abbinata:** un'etichetta di trave è stata trovata in modo univoco sullo stesso layer e nella fascia della trave.
- **Geometria di linee accoppiate:** è stata trovata una coppia di linee parallele, ma senza etichetta.

La colonna **motivazione** di ogni riga indica su quali indizi si basa la decisione.

## 10. Profilo normativo

Si sceglie in **Analisi → Normativa di progetto**. Vale per l'analisi successiva.

**Disegni europei** (anche le piante di esempio `demo_IT.dxf`, `demo_ES.dxf` e `demo_SV.dxf`): scegliere qui **EN 1998-1** prima dell'analisi. Le etichette europee delle travi (famiglie T, V e B) e i nomi dei layer delle pareti (ad es. BETONGVAGG, Stahlbetonwand, MURO + HA) sono riconosciuti solo con questo profilo; con il profilo predefinito un disegno simile può non mostrare alcuna trave accoppiata.

- **TBDY 2018 (Normativa sismica turca per gli edifici, 2018)**, predefinito. Definizione di parete: lato lungo / spessore **almeno 6** (7.6.1.2). Un rapporto di esattamente 6,0 è un tipo di parete candidato. Preselezione dei pilastri: lato corto 300 mm, diametro dei pilastri circolari 350 mm (7.3.1.1).
- **EN 1998-1:2004 (Eurocodice 8, sperimentale).** Parete: lw/bw **maggiore di 4** (5.1.2). Preselezione della sezione dei pilastri DCH 250 mm (5.5.1.2.2). Non ancora convalidato su tavole europee.
  Il nome *Eurocodice* cambia con la lingua; ogni paese pubblica la stessa norma tramite il proprio ente nazionale: UNI EN 1998-1 (Italia, «Eurocodice 8»), DIN EN 1998-1 (Germania, «Eurocode 8»), NF EN 1998-1 (Francia, «Eurocode 8»), UNE-EN 1998-1 (Spagna, «Eurocódigo 8»), SS-EN 1998-1 (Svezia, «Eurokod 8»), TS EN 1998-1 (Turchia). I valori delle Appendici nazionali (NA) non sono usati da questo programma.

Le preselezioni delle dimensioni dei pilastri *non sono rilievi di non conformità*. La classe fisica dell'elemento e la sua duttilità non si ricavano dalla tavola.

## 11. Esportazione

- **Esporta il DXF di analisi…:** il disegno sorgente con i risultati marcati su layer separati sovrapposti. Il file sorgente non viene sovrascritto.
- **Esporta l'elenco degli elementi (CSV)…:** una riga per elemento. Le intestazioni delle colonne sono nella lingua dell'interfaccia. Si apre con Excel, LibreOffice o Numbers.
- **Esporta i segni di controllo (JSON)…:** i risultati segnati come corretti o errati in questo disegno, con i dettagli della riga. Nessun nome di file viene scritto; il disegno è riconosciuto dalla sua impronta (SHA-256). Serve a misurare l'accuratezza del programma.
- **Scrivi gli assi stimati nel DXF (AKS_TAHMIN):** se la sorgente non ha assi, aggiunge su un layer separato gli assi stimati dai centri dei pilastri.

## 12. Tastiera e mouse

| Tasto | Azione |
|---|---|
| Ctrl+O | Apri un disegno |
| F | Adatta il disegno |
| + / − | Ingrandisci / riduci |
| Rotella | Ingrandisci sotto il puntatore |
| Trascinamento con il tasto centrale | Sposta la vista |
| Esc | Annulla l'interazione in corso (scelta dell'area, calibrazione) |
| Ctrl+F | Cerca nei risultati |
| Doppio clic su una riga | Vai all'elemento |
| F3 / Shift+F3 | Elemento incerto successivo / precedente |
| Ctrl+1 / Ctrl+2 / Ctrl+0 | Segna il risultato scelto corretto / errato, togli il segno |
| F1 | Questa guida |
| Ctrl+Q | Esci |

## 13. Situazioni frequenti

**«Impossibile determinare l'unità»**
L'intestazione DXF e le dimensioni delle sezioni si contraddicono. Controllate la scala nel cartiglio, poi scegliete l'unità a mano o calibrate.

**Troppi pilastri**
L'area contiene probabilmente anche una sezione, un dettaglio o una tabella dei pilastri. Restringete l'area alla sola pianta.

**Nessuna trave trovata**
Il layer delle travi forse non è stato trovato automaticamente. Scegliete il layer giusto per *Travi* nel pannello di sinistra.

**Pareti disegnate con linee singole**
Una linea singola non verifica lo spessore di una parete. Questi record restano incerti e non vengono contati come pareti.

**La tavola è una tavola di dettagli o tabelle**
Se il programma lo riconosce dai titoli, avvisa. SCA analizza le piante di carpenteria.

**Un DWG non si apre**
Salvate il DWG come DXF (2013 o successivo) in AutoCAD e aprite quel file.

## 14. Riga di comando

L'analisi funziona anche senza il programma desktop:

```
pafta-gui --dil it                                      # aprire l'interfaccia in una lingua
pafta-temizle pianta.dxf risultato.dxf --tek-plan       # file con una sola pianta
pafta-temizle tavola.dxf risultato.dxf --bolge X1 Y1 X2 Y2 --birim cm
pafta-temizle tavola.dwg risultato.dxf --dwg-okuyucu acadsharp --tek-plan
pafta-temizle pianta.dxf risultato.dxf --tek-plan --yonetmelik EN1998-1 --json
pafta-temizle pianta.dxf risultato.dxf --tek-plan --etiket-olcegi
```

`--bolge` è l'area di analisi in coordinate globali. `--etiket-olcegi` accetta la scala letta dalle etichette dei pilastri. `--json` scrive il rapporto in JSON.

La variabile d'ambiente `SCA_MOTOR_DILI` sceglie la lingua dei messaggi dell'analisi: tr, en, de, fr, it, es, sv.

## 15. Riservatezza e sicurezza

- I disegni **non vengono inviati** fuori dal vostro computer. Non serve una connessione a Internet.
- Il file sorgente è aperto in sola lettura. La sua impronta può essere confrontata prima e dopo l'analisi.
- Le impostazioni (lingua, file recenti, disposizione della finestra) sono salvate solo su questo computer.
- In caso di errore imprevisto o arresto anomalo, i dettagli vengono scritti in un **registro errori** locale (**Aiuto → Apri la cartella del registro errori**). Il percorso e il nome del disegno sono sostituiti da `<drawing>`, la cartella utente da `~`; nulla viene inviato. Potete allegare questo file a una segnalazione.
