; SCA · Structural CAD Analyzer: single-file Windows x64 setup (Inno Setup 6.3 or later).
;
; Installs the PyInstaller folder built by .github/workflows/windows-kurulum.yml for the
; current Windows user: no administrator rights, no Python, no .NET runtime, nothing is
; downloaded. Start-menu folder, optional desktop shortcut and an ordinary entry in
; Settings > Apps. Uninstalling removes every installed file. The user's settings, recent
; files list, calibrations and logs are kept unless the user asks to remove them (question
; at uninstall; /PURGEUSERDATA for a silent uninstall).
;
; Built by the workflow, from the repository root:
;   ISCC /DSurum=0.2.2b3 /DGorunenSurum=0.2.2-beta.3 /DSayisalSurum=0.2.2.0
;        /DKaynak=<repo>\dist\SCA /DCikti=<repo>\dist paketleme\windows\sca_kurulum.iss
; The program and this setup are not code-signed (CODE_SIGNING_POLICY.md).
; The AppId below identifies SCA for upgrades and uninstall: never change it.

#ifndef Surum
  #error Pass the package version, e.g. /DSurum=0.2.2b3
#endif
#ifndef SayisalSurum
  #error Pass the numeric version, e.g. /DSayisalSurum=0.2.2.0
#endif
#ifndef GorunenSurum
  #define GorunenSurum Surum
#endif
#ifndef Depo
  #define Depo AddBackslash(SourcePath) + "..\.."
#endif
#ifndef Kaynak
  #define Kaynak Depo + "\dist\SCA"
#endif
#ifndef Cikti
  #define Cikti Depo + "\dist"
#endif

[Setup]
AppId={{DD5E0702-B1C7-4DE3-A572-38BFD09CF35A}
AppName=Structural CAD Analyzer
AppVersion={#GorunenSurum}
AppVerName=SCA · Structural CAD Analyzer {#GorunenSurum}
AppPublisher=SCA open-source project
AppPublisherURL=https://github.com/serhanapak/pafta_araci
AppSupportURL=https://github.com/serhanapak/pafta_araci/issues
AppUpdatesURL=https://github.com/serhanapak/pafta_araci/releases
AppCopyright=Copyright (c) 2026 serhanapak. MIT License.
VersionInfoVersion={#SayisalSurum}
VersionInfoProductName=Structural CAD Analyzer
VersionInfoProductVersion={#SayisalSurum}
VersionInfoProductTextVersion={#GorunenSurum}
VersionInfoTextVersion={#GorunenSurum}
VersionInfoDescription=SCA · Structural CAD Analyzer {#GorunenSurum} setup
DefaultDirName={autopf}\SCA
DefaultGroupName=SCA
DisableProgramGroupPage=yes
; Per-user only: no administrator rights, and the user-data paths removed on request
; ({localappdata}, {userappdata}, HKCU) are always the installing user's own.
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0.17763
LicenseFile={#Depo}\LICENSE
OutputDir={#Cikti}
OutputBaseFilename=SCA-v{#GorunenSurum}-win-x64-setup
SetupIconFile={#Depo}\gui\varliklar\sca\SCA.ico
UninstallDisplayIcon={app}\SCA.exe
UninstallDisplayName=SCA · Structural CAD Analyzer {#GorunenSurum}
WizardStyle=modern
Compression=lzma2/max
SolidCompression=yes
LZMAUseSeparateProcess=yes
CloseApplications=yes
RestartApplications=no
ShowLanguageDialog=auto
SetupLogging=yes
ChangesAssociations=no
ChangesEnvironment=no

[Languages]
Name: "en"; MessagesFile: "compiler:Default.isl"; InfoBeforeFile: "bilgi\beta_en.txt"
Name: "tr"; MessagesFile: "compiler:Languages\Turkish.isl"; InfoBeforeFile: "bilgi\beta_tr.txt"
Name: "de"; MessagesFile: "compiler:Languages\German.isl"; InfoBeforeFile: "bilgi\beta_de.txt"
Name: "fr"; MessagesFile: "compiler:Languages\French.isl"; InfoBeforeFile: "bilgi\beta_fr.txt"
Name: "it"; MessagesFile: "compiler:Languages\Italian.isl"; InfoBeforeFile: "bilgi\beta_it.txt"
Name: "es"; MessagesFile: "compiler:Languages\Spanish.isl"; InfoBeforeFile: "bilgi\beta_es.txt"
Name: "sv"; MessagesFile: "compiler:Languages\Swedish.isl"; InfoBeforeFile: "bilgi\beta_sv.txt"

[CustomMessages]
en.UygulamaAciklamasi=Reads a reinforced-concrete formwork plan (DXF/DWG) and lists columns, walls and beams for checking
en.OrnekPaftalar=Sample plans
en.KisaKilavuz=Quick start guide
en.DegerlendirmeFormu=Tester evaluation form
en.KilavuzuAc=Open the quick start guide
en.KilavuzDosyasi=QUICK_START_GUIDE.html
en.FormDosyasi=TESTER_EVALUATION_FORM.html
en.VeriSilSoru=Also remove the SCA settings, the recent files list, the Check column marks (✓/✗), calibrations and log files of this Windows user?%n%nChoose No to keep them for a later installation.
tr.UygulamaAciklamasi=Betonarme kalıp planını (DXF/DWG) okur; kolon, perde ve kirişleri kontrol için listeler
tr.OrnekPaftalar=Örnek paftalar
tr.KisaKilavuz=Kısa kullanım kılavuzu
tr.DegerlendirmeFormu=Test değerlendirme formu
tr.KilavuzuAc=Kısa kullanım kılavuzunu aç
tr.KilavuzDosyasi=KISA_KULLANIM_KILAVUZU.html
tr.FormDosyasi=TESTER_DEGERLENDIRME_FORMU.html
tr.VeriSilSoru=Bu Windows kullanıcısına ait SCA ayarları, son açılan dosyalar listesi, Kontrol sütunundaki işaretler (✓/✗), kalibrasyonlar ve günlük dosyaları da silinsin mi?%n%nDaha sonraki bir kurulum için saklamak isterseniz Hayır'ı seçin.
de.UygulamaAciklamasi=Liest einen Stahlbeton-Schalplan (DXF/DWG) und listet Stützen, Wände und Balken zur Prüfung auf
de.OrnekPaftalar=Beispielpläne
de.KisaKilavuz=Kurzanleitung
de.DegerlendirmeFormu=Bewertungsbogen für Tester
de.KilavuzuAc=Kurzanleitung öffnen
de.KilavuzDosyasi=QUICK_START_GUIDE.html
de.FormDosyasi=TESTER_EVALUATION_FORM.html
de.VeriSilSoru=Auch die SCA-Einstellungen, die Liste der zuletzt geöffneten Dateien, die Markierungen der Spalte „Prüfung“ (✓/✗), die Kalibrierungen und die Protokolldateien dieses Windows-Benutzers entfernen?%n%nWählen Sie „Nein“, um sie für eine spätere Installation zu behalten.
fr.UygulamaAciklamasi=Lit un plan de coffrage en béton armé (DXF/DWG) et liste les poteaux, voiles et poutres à vérifier
fr.OrnekPaftalar=Plans d'exemple
fr.KisaKilavuz=Guide de démarrage rapide
fr.DegerlendirmeFormu=Formulaire d'évaluation du testeur
fr.KilavuzuAc=Ouvrir le guide de démarrage rapide
fr.KilavuzDosyasi=QUICK_START_GUIDE.html
fr.FormDosyasi=TESTER_EVALUATION_FORM.html
fr.VeriSilSoru=Supprimer aussi les paramètres de SCA, la liste des fichiers récents, les marques de la colonne « Contrôle » (✓/✗), les étalonnages et les fichiers journaux de cet utilisateur Windows ?%n%nChoisissez Non pour les conserver en vue d'une installation ultérieure.
it.UygulamaAciklamasi=Legge una carpenteria in cemento armato (DXF/DWG) ed elenca pilastri, pareti e travi da verificare
it.OrnekPaftalar=Piante di esempio
it.KisaKilavuz=Guida rapida
it.DegerlendirmeFormu=Modulo di valutazione del tester
it.KilavuzuAc=Apri la guida rapida
it.KilavuzDosyasi=QUICK_START_GUIDE.html
it.FormDosyasi=TESTER_EVALUATION_FORM.html
it.VeriSilSoru=Rimuovere anche le impostazioni di SCA, l'elenco dei file recenti, i segni della colonna «Controllo» (✓/✗), le calibrazioni e i file di registro di questo utente Windows?%n%nScegliere No per conservarli per un'installazione successiva.
es.UygulamaAciklamasi=Lee un plano de encofrado de hormigón armado (DXF/DWG) y enumera pilares, muros y vigas para su revisión
es.OrnekPaftalar=Planos de ejemplo
es.KisaKilavuz=Guía de inicio rápido
es.DegerlendirmeFormu=Formulario de evaluación de la prueba
es.KilavuzuAc=Abrir la guía de inicio rápido
es.KilavuzDosyasi=QUICK_START_GUIDE.html
es.FormDosyasi=TESTER_EVALUATION_FORM.html
es.VeriSilSoru=¿Eliminar también la configuración de SCA, la lista de archivos recientes, las marcas de la columna «Revisión» (✓/✗), las calibraciones y los archivos de registro de este usuario de Windows?%n%nElija No para conservarlos para una instalación posterior.
sv.UygulamaAciklamasi=Läser en formritning i armerad betong (DXF/DWG) och listar pelare, väggar och balkar för kontroll
sv.OrnekPaftalar=Exempelritningar
sv.KisaKilavuz=Snabbstartsguide
sv.DegerlendirmeFormu=Utvärderingsformulär för testare
sv.KilavuzuAc=Öppna snabbstartsguiden
sv.KilavuzDosyasi=QUICK_START_GUIDE.html
sv.FormDosyasi=TESTER_EVALUATION_FORM.html
sv.VeriSilSoru=Ta även bort SCA:s inställningar, listan över senaste filer, markeringarna i kolumnen ”Kontroll” (✓/✗), kalibreringar och loggfiler för den här Windows-användaren?%n%nVälj Nej för att behålla dem till en senare installation.

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[InstallDelete]
; An upgrade must not run on modules left by an older build. Only an SCA installation is
; cleaned: an _internal folder of another program in a folder the user chose is not ours
; (Beta 3 independent audit, L3).
Type: filesandordirs; Name: "{app}\_internal"; Check: OncekiScaKurulumu

[Files]
; The zip package's shortcut script is not needed: setup makes the shortcuts.
Source: "{#Kaynak}\*"; Excludes: "Kisayollari-Kur.ps1"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\SCA · Structural CAD Analyzer"; Filename: "{app}\SCA.exe"; WorkingDir: "{app}"; Comment: "{cm:UygulamaAciklamasi}"
Name: "{group}\{cm:OrnekPaftalar}"; Filename: "{app}\demo"
Name: "{group}\{cm:KisaKilavuz}"; Filename: "{app}\belgeler\{cm:KilavuzDosyasi}"
Name: "{group}\{cm:DegerlendirmeFormu}"; Filename: "{app}\belgeler\{cm:FormDosyasi}"
Name: "{group}\{cm:UninstallProgram,SCA}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\SCA · Structural CAD Analyzer"; Filename: "{app}\SCA.exe"; WorkingDir: "{app}"; Comment: "{cm:UygulamaAciklamasi}"; Tasks: desktopicon

[Registry]
; The interface opens in the language chosen for setup. A language the user has already
; chosen in SCA is kept (QSettings "SCA"/"Structural CAD Analyzer", key arayuz/dil).
Root: HKCU; Subkey: "Software\SCA\Structural CAD Analyzer\arayuz"; ValueType: string; ValueName: "dil"; ValueData: "{language}"; Flags: createvalueifdoesntexist

[Run]
Filename: "{app}\SCA.exe"; Description: "{cm:LaunchProgram,SCA}"; WorkingDir: "{app}"; Flags: nowait postinstall skipifsilent
Filename: "{app}\belgeler\{cm:KilavuzDosyasi}"; Description: "{cm:KilavuzuAc}"; Flags: shellexec nowait postinstall skipifsilent unchecked

[UninstallDelete]
; Only files setup installed are removed. Result folders written next to SCA.exe by the
; packaged field-test script (test-result-*) are the tester's evidence and are kept, so the
; program folder stays when they exist.
Type: dirifempty; Name: "{app}"

[Code]
{ Settings (registry), the recent-file list in them, calibrations and logs belong to the
  user. An ordinary uninstall keeps them, as Windows programs do; the user is asked. A
  silent uninstall removes them only with /PURGEUSERDATA. }
const
  AyarAnahtari = 'Software\SCA\Structural CAD Analyzer';
  UstAnahtar = 'Software\SCA';
  VeriKlasoru = 'Structural CAD Analyzer';

function OncekiScaKurulumu(): Boolean;
begin
  { The chosen folder already holds SCA: its program file is there. }
  Result := FileExists(ExpandConstant('{app}\SCA.exe'));
end;

function KullaniciVerisiSilinsin(): Boolean;
begin
  if UninstallSilent then
    Result := Pos('/PURGEUSERDATA', Uppercase(GetCmdTail)) > 0
  else
    Result := MsgBox(CustomMessage('VeriSilSoru'), mbConfirmation, MB_YESNO or MB_DEFBUTTON2) = IDYES;
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
begin
  if CurUninstallStep = usPostUninstall then
  begin
    if KullaniciVerisiSilinsin() then
    begin
      RegDeleteKeyIncludingSubkeys(HKCU, AyarAnahtari);
      RegDeleteKeyIfEmpty(HKCU, UstAnahtar);
      DelTree(ExpandConstant('{localappdata}\') + VeriKlasoru, True, True, True);
      DelTree(ExpandConstant('{userappdata}\') + VeriKlasoru, True, True, True);
    end;
  end;
end;
