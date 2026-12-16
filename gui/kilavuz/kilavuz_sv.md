# Användarhandbok för SCA

> **Ladda endast upp formritningen i armerad betong för ett enda våningsplan. Att ladda upp arkitektritningar, sektioner, armeringsdetaljer eller blandade blad kan ge felaktiga analysresultat.** Användaren ansvarar för att förbereda ritningen som en separat DWG/DXF-fil i AutoCAD (WBLOCK).

SCA (Structural CAD Analyzer) hittar kandidater till **pelare**, **väggar** och **balkar** i formritningar för betongbjälklag (DXF/DWG). Programmet läser geometrin och texterna på ritningen.

Resultaten är **kandidater**. Använd dem inte för dimensionering, mängdberäkning eller beslut enligt regelverk förrän en ingenjör har granskat dem.

## Innehåll

1. Vad programmet gör och inte gör
2. Snabbstart
3. Fönstrets uppbyggnad
4. Öppna en ritning
5. Välja analysområde
6. Enhet och skala
7. Lager
8. Analys och resultat
9. Klassernas betydelse
10. Regelprofil
11. Export
12. Tangentbord och mus
13. Vanliga situationer
14. Kommandorad
15. Integritet och säkerhet

## 1. Vad programmet gör och inte gör

**Det gör**
- Hittar pelarsektioner (rektanglar, cirklar och sammansatta L/T/U-sektioner) i den valda planen och mäter deras kortsida och långsida.
- Delar upp vertikala element i **pelarkandidater** och **väggtypskandidater**. Uppdelningen bygger på förhållandet långsida / kortsida och på beteckningarna på ritningen (S1, P3, SW2, PB…).
- Hittar linjepar för balkar och matchar balkbeteckningar (t.ex. K101 25/60) och deras bredd.
- Läser axlar och axelbeteckningar. Saknar källan axlar uppskattas de från pelarnas centrum.
- Kontrollerar ritningens enhet (mm / cm / m) mot sektionsmått och pelarbeteckningar.
- Lämnar resultatet som en separat DXF (markerad ritning) och som en CSV-tabell.

**Det gör inte**
- Ändrar **aldrig** käll-DWG/DXF. Varje utdata är en separat fil.
- Bärverksberäkningar, armeringskontroller eller beslut om överensstämmelse med regelverk.
- Räknar arkitektritningar, sektioner, detaljer och tabeller som planer. Det varnar i stället.
- Visar inte i listan över ändkonturer om en balkände når en vägg: listan söker bara i lager med rollen **pelare**, inte i vägglager. Att en vägg saknas där betyder inte att kontakt saknas. En kontakt är en geometrisk iakttagelse, inte ett verifierat upplag.
- Föreslår ingen skala utifrån texter inuti block. Välj enheten för hand eller kalibrera på sådana ritningar.
- Mäter inte en blandad ritning (planer och detaljer i olika skalor) korrekt med en enda skala: ser skalförslaget motstridiga skalor stoppar det. Begränsa analysområdet till en plan.

## 2. Snabbstart

1. **Arkiv → Öppna DXF / DWG…** (Ctrl+O), eller dra filen till fönstret.
2. Om ritningsbladet har flera planer, välj en i **planlistan** i verktygsfältet. Finns ingen lista, använd **1 · Välj område** och dra en rektangel runt en plan.
3. Tryck på **2 · Analysera område**.
4. Läs först raden **Sammanfattning** i resultatpanelen. Dubbelklicka på en rad för att gå till elementet.
5. Spara resultatet med **Arkiv → Exportera elementlista (CSV)…** eller **Exportera analys-DXF…**.

## 3. Fönstrets uppbyggnad

- **Mitten:** ritningen. Mushjulet zoomar vid pekaren; dra med mittknappen för att panorera.
- **Vänster: Källager**
  - *Analysens indatalager* överst bestämmer vilket lager varje roll använder (Pelare, Balkar, Väggar, Axlar). *Automatisk* räcker för de flesta ritningar.
  - Lagerträdet nedanför ändrar **bara synligheten**; det påverkar inte analysen.
  - Högerklick på ett lager ger *Visa bara detta lager* (som LAYISO i AutoCAD).
- **Höger: Egenskaper:** detaljer om valt objekt eller resultat.
- **Nederst: Analysresultat:** sammanfattning, elementlista, iakttagelser. Ctrl+F söker i resultaten.
- **Statusfält:** pekarens koordinater (råa ritningsenheter), enhetsstatus, valt område, öppen fil. Medan en ritning läses eller analyseras visas förlopp och förfluten tid i koordinaternas ställe; under en analys visas knappen **Avbryt analysen** bredvid. Korta meddelanden (nästa steg, exportresultat) visas också där.
- **Visa → Tema:** fönsterfärger *Följ systemet*, *Ljust* eller *Mörkt*; valet sparas. Ritytans bakgrund är ett separat val: **Visa → Arbetsyta →** *Ljust* eller *Mörkt*.
- **Första start:** *Snabbstart* visas en gång när programmet öppnas första gången; sedan finns den i menyn *Hjälp*.

## 4. Öppna en ritning

- **DXF** läses direkt.
- **DWG** omvandlas till en tillfällig DXF med den medföljande läsaren ACadSharp. Inget skrivs till käll-DWG. Saknas läsaren säger programmet det; spara DWG som DXF i AutoCAD och öppna den.
- **Arkiv → Senaste filer** sparar de åtta senaste filerna.
- **Visa → Ritningsinformation…** visar antal lager, objekttyper och enhetshuvudet ($INSUNITS).

## 5. Välja analysområde

Ett ritningsblad innehåller ofta flera planer, sektioner, detaljer och tabeller. Programmet analyserar bara objekten **inom det valda området**. Objekt som korsar områdets kant lämnas utanför.

- **Planlista:** hittas rubriker som ”… KAT KALIP PLANI” och pelarna ovanför dem, listas planerna i verktygsfältet. Väljer du en markeras dess ram. Kontrollera före analysen att ramen täcker hela planen.
- **1 · Välj område:** dra en rektangel i ritningen. Esc avbryter.
- **Hela ritningen = en plan:** innehåller filen bara en plan analyseras hela ritningen utan område.

Utan valt område och utan deklaration om en enda plan ger programmet inga fysiska mått. På ett blandat blad skulle sektioner och detaljer annars kunna räknas som pelare.

## 6. Enhet och skala

Fältet **Enhet** i verktygsfältet:

- **Auto (säker):** enheten tas från DXF-huvudet och de uppmätta sektionerna. Motsäger de varandra, eller räcker inte indicierna, stoppar analysen och visar vad den hittade.
- **mm / cm / m:** du väljer enheten. Resultaten visar den som *användarens antagande*.

**Pappersskala (t.ex. 1/50, pappersmeter):** vissa ritningar är ritade i meter på papperet; vid 1/50 mäter en pelare på 30 cm då 0,006 enheter. I så fall läser programmet pelarbeteckningarna (t.ex. S1 30/60) och föreslår en skala. Godta den **bara om den stämmer med skalan i namnrutan**.

**Kalibrera:** välj två punkter med känt avstånd och ange den verkliga längden. Fästning mot ändpunkt och mittpunkt finns. Kalibreringen gäller bara det valda området och sparas med filens fingeravtryck (SHA-256). **Rensa kalibrering** tar bort den aktiva skalan.

## 7. Lager

Programmet söker lagren för pelare, balkar, väggar och axlar utifrån namn och innehåll (KOLON, COLUMN, PERDE, WALL, KIRIS, BEAM, AKS, GRID…).

Svenska lagernamn (PELARE, BALK, VÄGG) känns inte igen automatiskt ännu. Välj då rätt lager under *Analysens indatalager* i vänstra panelen. Valet gäller nästa analys.

Vissa Sta4CAD-ritningar namnger lager efter pennummer (PENC1, PENC2…). Där hittar programmet pelare från LINE-rektanglar och markeringspunkter, och tar som balklager det lager som bär balkbeteckningarna.

## 8. Analys och resultat

**2 · Analysera område** kör analysen i bakgrunden. Tar den lång tid stoppar **Avbryt analysen** (knappen i statusfältet eller Analys → Avbryt analysen) den vid en säker punkt.

I resultatpanelen:
- **Sammanfattning:** antal pelarkandidater, väggtypskandidater, gränsfall, osäkra poster och balkar; status för enhet och skala.
- **Elementlista:** för varje element beteckning, sektion (kort × lång), förhållande, klass och motivering. Dubbelklicka på en rad för att gå till elementet.
- **Nästa osäker ▶ / ◀ Föregående osäker** (F3 / Shift+F3): går igenom de osäkra posterna och gränsfallen i tur och ordning och zoomar till var och en. Följ den ordningen vid den manuella granskningen.
- **Kolumnen Kontroll:** högerklicka på en rad, eller tryck Ctrl+1 / Ctrl+2, för att markera resultatet som **rätt (✓)** eller **fel (✗)**; Ctrl+0 tar bort markeringen. Markeringarna sparas på den här datorn under ritningens fingeravtryck (SHA-256) och visas igen när samma ritning analyseras på nytt. Varken filnamn eller ritningens innehåll sparas.
- **Iakttagelser:** varningar som enhetskonflikt, omatchad beteckning eller objekt ritade ovanpå varandra.
- **Överlägg:** resultat för pelare, väggar, balkar och axlar visas eller döljs var för sig. *Visa → Dämpa källritningen bakom resultaten* lyfter fram resultaten.

## 9. Klassernas betydelse

| Klass | Betydelse |
|---|---|
| Pelarkandidat | Sektionens förhållande ligger inom gränsen för pelare; en beteckning eller geometrin stöder en pelare. |
| Väggtypskandidat | Förhållandet överstiger gränsen för väggar (≥ 6 enligt TBDY 2018), eller det finns en väggbeteckning eller väggdetalj. |
| Konturen behöver granskas | Förhållandet ligger mycket nära gränsen eller indicierna motsäger varandra; granska för hand. |
| Osäker | Geometrin kunde inte verifieras som en sluten sektion, eller indicierna räcker inte. |

För balkar:
- **Etikett i källritningen matchad:** en balkbeteckning hittades entydigt på samma lager och inom balkens band.
- **Parad linjegeometri:** ett parallellt linjepar hittades, men ingen beteckning.

Kolumnen **motivering** på varje rad anger vilka indicier beslutet bygger på.

## 10. Regelprofil

Väljs under **Analys → Dimensioneringsregler**. Gäller nästa analys.

**Europeiska ritningar** (även exempelritningarna `demo_IT.dxf`, `demo_ES.dxf` och `demo_SV.dxf`): välj **EN 1998-1** här före analysen. Europeiska balketiketter (familjerna T, V och B) och lagernamn för väggar (t.ex. BETONGVAGG, Stahlbetonwand, MURO + HA) känns igen bara med denna profil; med standardprofilen kan en sådan ritning sakna parade balkar.

- **TBDY 2018 (Turkiets jordbävningsföreskrifter för byggnader, 2018)**, standard. Väggdefinition: långsida / tjocklek **minst 6** (7.6.1.2). Ett förhållande på exakt 6,0 är en väggtypskandidat. Förgranskning av pelare: kortsida 300 mm, diameter för cirkulära pelare 350 mm (7.3.1.1).
- **EN 1998-1:2004 (Eurokod 8, experimentell).** Vägg: lw/bw **större än 4** (5.1.2). Förgranskning av sektion för DCH-pelare 250 mm (5.5.1.2.2). Ännu inte validerad på europeiska ritningar.
  Namnet *Eurokod* skiljer sig mellan språk; varje land ger ut samma standard genom sitt standardiseringsorgan: SS-EN 1998-1 (Sverige, ”Eurokod 8”), DIN EN 1998-1 (Tyskland, ”Eurocode 8”), NF EN 1998-1 (Frankrike, ”Eurocode 8”), UNI EN 1998-1 (Italien, ”Eurocodice 8”), UNE-EN 1998-1 (Spanien, ”Eurocódigo 8”), TS EN 1998-1 (Turkiet). Värden från nationella bilagor (NA) används inte av detta program.

Förgranskningarna av pelarmått är *inga iakttagelser om bristande överensstämmelse*. Elementets fysiska klass och duktilitet framgår inte av ritningen.

## 11. Export

- **Exportera analys-DXF…:** källritningen med resultaten markerade på separata lager ovanpå. Källfilen skrivs inte över.
- **Exportera elementlista (CSV)…:** en rad per element. Kolumnrubrikerna är på gränssnittets språk. Öppnas i Excel, LibreOffice eller Numbers.
- **Exportera kontrollmarkeringar (JSON)…:** resultaten du markerat som rätt eller fel i ritningen, med radernas uppgifter. Inget filnamn skrivs; ritningen känns igen på sitt fingeravtryck (SHA-256). Används för att mäta programmets träffsäkerhet.
- **Skriv uppskattade axlar till DXF (AKS_TAHMIN):** saknar källan axlar läggs de axlar som uppskattats från pelarnas centrum till på ett separat lager.

## 12. Tangentbord och mus

| Tangent | Funktion |
|---|---|
| Ctrl+O | Öppna ritning |
| F | Anpassa ritningen |
| + / − | Zooma in / ut |
| Mushjul | Zooma vid pekaren |
| Dra med mittknappen | Panorera |
| Esc | Avbryt pågående interaktion (områdesval, kalibrering) |
| Ctrl+F | Sök i resultaten |
| Dubbelklicka på en rad | Gå till elementet |
| F3 / Shift+F3 | Nästa / föregående osäkra post |
| Ctrl+1 / Ctrl+2 / Ctrl+0 | Markera valt resultat som rätt / fel, ta bort markeringen |
| F1 | Denna handbok |
| Ctrl+Q | Avsluta |

## 13. Vanliga situationer

**”Enheten kunde inte bestämmas”**
DXF-huvudet och sektionsmåtten motsäger varandra. Kontrollera skalan i namnrutan och välj sedan enheten för hand eller kalibrera.

**Alldeles för många pelare**
Området innehåller troligen också en sektion, en detalj eller en pelartabell. Begränsa området till planen.

**Inga balkar hittades**
Balklagret hittades kanske inte automatiskt. Välj rätt lager för *Balkar* i vänstra panelen.

**Väggar ritade som enkla linjer**
En enkel linje verifierar inte en väggs tjocklek. Sådana poster förblir osäkra och räknas inte som väggar.

**Bladet är ett detalj- eller tabellblad**
Känner programmet igen det från rubrikerna varnar det. SCA analyserar formritningar för bjälklag.

**En DWG öppnas inte**
Spara DWG som DXF (2013 eller senare) i AutoCAD och öppna den filen.

## 14. Kommandorad

Analysen fungerar också utan skrivbordsprogrammet:

```
pafta-gui --dil sv                                    # öppna gränssnittet på ett visst språk
pafta-temizle plan.dxf resultat.dxf --tek-plan        # fil med en enda plan
pafta-temizle blad.dxf resultat.dxf --bolge X1 Y1 X2 Y2 --birim cm
pafta-temizle blad.dwg resultat.dxf --dwg-okuyucu acadsharp --tek-plan
pafta-temizle plan.dxf resultat.dxf --tek-plan --yonetmelik EN1998-1 --json
pafta-temizle plan.dxf resultat.dxf --tek-plan --etiket-olcegi
```

`--bolge` är analysområdet i världskoordinater. `--etiket-olcegi` godtar skalan som lästs från pelarbeteckningarna. `--json` skriver rapporten som JSON.

Miljövariabeln `SCA_MOTOR_DILI` väljer språk för analysens meddelanden: tr, en, de, fr, it, es, sv.

## 15. Integritet och säkerhet

- Ritningar **skickas inte** från din dator. Ingen internetanslutning behövs.
- Källfilen öppnas skrivskyddad. Dess fingeravtryck kan jämföras före och efter analysen.
- Inställningar (språk, senaste filer, fönsterlayout) sparas bara på den här datorn.
- Vid ett oväntat fel eller en krasch skrivs detaljerna till en lokal **fellogg** (**Hjälp → Öppna mappen med fellogg**). Ritningens sökväg och namn ersätts med `<drawing>` och användarmappen med `~`; ingenting skickas. Du kan bifoga filen till en felrapport.
