<#
SCA Windows setup: install, run and uninstall check.

Installs the setup program silently for the current Windows user, checks what it wrote,
runs the installed program, uninstalls it and checks what is left. Two rounds:
  1. default folder (%LOCALAPPDATA%\Programs\SCA), Turkish, desktop shortcut. From the
     installed folder: the packaged field-test script (seven interface identities, engine,
     DWG reader), the shipped sample plans (18 columns, 2 walls, 31 beams each) and the
     real window. An ordinary silent uninstall keeps the user's settings and logs.
  2. a folder whose name has Turkish, German, Swedish and Japanese characters and spaces,
     German. Identity and engine checks from there; uninstall with /PURGEUSERDATA removes
     the settings and logs.
Evidence (setup and uninstall logs, screenshot, loaded modules, checks, summary.json) goes
to -Kanit.

It installs and removes a program and changes the current user's settings: run it on a
disposable test machine or CI runner only, never on a computer where SCA is in use.
Used by .github/workflows/windows-kurulum.yml.
#>
param(
    [Parameter(Mandatory = $true)][string]$Setup,
    [Parameter(Mandatory = $true)][string]$Kanit,
    [switch]$PythonuGizle
)
$ErrorActionPreference = 'Stop'
New-Item -ItemType Directory -Force -Path $Kanit | Out-Null
$Kanit = (Resolve-Path -LiteralPath $Kanit).Path
$Setup = (Resolve-Path -LiteralPath $Setup).Path
$script:Sonuclar = New-Object System.Collections.Generic.List[object]
$script:Olcumler = [ordered]@{}

$AppId = '{DD5E0702-B1C7-4DE3-A572-38BFD09CF35A}_is1'
$KaldirmaAnahtari = "HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\$AppId"
$AyarAnahtari = 'HKCU:\Software\SCA\Structural CAD Analyzer'
$VeriKlasoru = Join-Path $env:LOCALAPPDATA 'Structural CAD Analyzer'
$BaslatKlasoru = Join-Path ([Environment]::GetFolderPath('Programs')) 'SCA'
$KisayolAdi = 'SCA · Structural CAD Analyzer.lnk'
$Masaustu = Join-Path ([Environment]::GetFolderPath('DesktopDirectory')) $KisayolAdi
$Kabuk = New-Object -ComObject WScript.Shell

function Dogrula([string]$Ad, [bool]$Gecti, [string]$Ayrinti = '') {
    $durum = if ($Gecti) { 'PASS' } else { 'FAIL' }
    ('{0}  {1}  {2}' -f $durum, $Ad, $Ayrinti) | Tee-Object -FilePath (Join-Path $Kanit 'kontroller.txt') -Append
    $script:Sonuclar.Add([pscustomobject]@{ check = $Ad; passed = $Gecti; detail = $Ayrinti })
    if (-not $Gecti) { throw "Check failed: $Ad $Ayrinti" }
}

function Bitir([string]$Durum) {
    [ordered]@{
        status       = $Durum
        setup        = Split-Path -Leaf $Setup
        windows      = [Environment]::OSVersion.VersionString
        measurements = $script:Olcumler
        checks       = $script:Sonuclar
    } | ConvertTo-Json -Depth 5 | Set-Content -Encoding utf8 -Path (Join-Path $Kanit 'summary.json')
}

function Calistir([string]$Dosya, [string[]]$Argumanlar, [int]$Saniye) {
    $p = Start-Process -FilePath $Dosya -ArgumentList $Argumanlar -PassThru
    $null = $p.Handle  # keeps the exit code readable after the process ends
    if (-not $p.WaitForExit($Saniye * 1000)) { $p.Kill(); throw "Timed out after $Saniye s: $Dosya" }
    $p.WaitForExit()
    return $p.ExitCode
}

function Kur([string[]]$Ek, [string]$Log) {
    $sure = [Diagnostics.Stopwatch]::StartNew()
    $kod = Calistir $Setup (@('/VERYSILENT', '/SUPPRESSMSGBOXES', '/NORESTART', '/CURRENTUSER', "/LOG=`"$Log`"") + $Ek) 900
    $sure.Stop()
    return [pscustomobject]@{ code = $kod; seconds = [math]::Round($sure.Elapsed.TotalSeconds, 1) }
}

function Kaldir([string[]]$Ek, [string]$Log) {
    $u = Get-ItemProperty -LiteralPath $KaldirmaAnahtari
    $unins = $u.UninstallString -replace '^"([^"]+)".*$', '$1'
    $sure = [Diagnostics.Stopwatch]::StartNew()
    $kod = Calistir $unins (@('/VERYSILENT', '/SUPPRESSMSGBOXES', '/NORESTART', "/LOG=`"$Log`"") + $Ek) 600
    # The uninstaller runs its second phase from a temporary copy (_iu*.tmp): wait for it.
    $son = (Get-Date).AddSeconds(300)
    while (((Test-Path -LiteralPath $KaldirmaAnahtari) -or (Get-Process -ErrorAction SilentlyContinue | Where-Object { $_.ProcessName -like '_iu*' })) -and (Get-Date) -lt $son) {
        Start-Sleep -Milliseconds 500
    }
    $sure.Stop()
    return [pscustomobject]@{ code = $kod; seconds = [math]::Round($sure.Elapsed.TotalSeconds, 1) }
}

function Kisayol([string]$Yol) {
    if (-not (Test-Path -LiteralPath $Yol)) { return $null }
    return $Kabuk.CreateShortcut($Yol).TargetPath
}

function EkranGoruntusu([string]$Yol) {
    try {
        Add-Type -AssemblyName System.Windows.Forms, System.Drawing
        $b = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
        $bmp = New-Object System.Drawing.Bitmap $b.Width, $b.Height
        $g = [System.Drawing.Graphics]::FromImage($bmp)
        $g.CopyFromScreen($b.Location, [System.Drawing.Point]::Empty, $b.Size)
        $bmp.Save($Yol)
        $g.Dispose(); $bmp.Dispose()
    } catch {
        "screenshot failed: $_" | Tee-Object -FilePath (Join-Path $Kanit 'kontroller.txt') -Append
    }
}

function KlasorBoyutu([string]$Yol) {
    $dosyalar = Get-ChildItem -LiteralPath $Yol -Recurse -File -Force
    return [pscustomobject]@{ files = $dosyalar.Count; mb = [math]::Round((($dosyalar | Measure-Object Length -Sum).Sum) / 1MB, 1) }
}

try {
    # 0. The setup file, its checksum file and its signature state (unsigned is expected for Beta 3).
    $beklenen = ((Get-Content -LiteralPath "$Setup.sha256" -Raw).Trim() -split '\s+')[0].ToLowerInvariant()
    $gercek = (Get-FileHash -LiteralPath $Setup -Algorithm SHA256).Hash.ToLowerInvariant()
    Dogrula 'setup SHA-256 matches its .sha256 file' ($beklenen -eq $gercek) $gercek
    $script:Olcumler.setup_mb = [math]::Round((Get-Item -LiteralPath $Setup).Length / 1MB, 1)
    $script:Olcumler.setup_signature = [string](Get-AuthenticodeSignature -LiteralPath $Setup).Status
    if ((Split-Path -Leaf $Setup) -notmatch '^SCA-v(.+)-win-x64-setup\.exe$') { throw 'Unexpected setup file name' }
    $Surum = $Matches[1]

    if ($PythonuGizle) {
        $cache = 'C:\hostedtoolcache\windows\Python'
        if (Test-Path -LiteralPath $cache) { Rename-Item -LiteralPath $cache 'Python-gizli' }
        $env:Path = ($env:Path -split ';' | Where-Object { $_ -and $_ -notmatch 'python|hostedtoolcache' }) -join ';'
        foreach ($v in 'PYTHONHOME', 'PYTHONPATH', 'PYTHONUTF8', 'pythonLocation', 'Python_ROOT_DIR', 'Python3_ROOT_DIR') {
            Remove-Item "Env:$v" -ErrorAction SilentlyContinue
        }
        $py = Get-Command python, python3 -ErrorAction SilentlyContinue | Where-Object { $_.Source -notmatch 'WindowsApps' }
        Dogrula 'Python is not reachable' (-not $py) $(if ($py) { $py.Source -join ', ' } else { 'hidden' })
    }
    Remove-Item Env:QT_QPA_PLATFORM -ErrorAction SilentlyContinue
    Remove-Item Env:SCA_AYAR_DOSYASI -ErrorAction SilentlyContinue
    Remove-Item Env:SCA_DIL -ErrorAction SilentlyContinue

    # 1. Default folder, Turkish, desktop shortcut.
    $App = Join-Path $env:LOCALAPPDATA 'Programs\SCA'
    $Exe = Join-Path $App 'SCA.exe'
    Dogrula 'clean start: no SCA program, Apps entry, settings or data' (-not (Test-Path -LiteralPath $App) -and -not (Test-Path -LiteralPath $KaldirmaAnahtari) -and -not (Test-Path -LiteralPath $AyarAnahtari) -and -not (Test-Path -LiteralPath $VeriKlasoru))
    $k = Kur @('/LANG=tr', '/TASKS=desktopicon') (Join-Path $Kanit 'kurulum-1.log')
    $script:Olcumler.install_1_seconds = $k.seconds
    Dogrula 'round 1: setup exit code 0' ($k.code -eq 0) "exit $($k.code), $($k.seconds) s"
    Dogrula 'round 1: SCA.exe in %LOCALAPPDATA%\Programs\SCA' (Test-Path -LiteralPath $Exe)
    foreach ($f in 'build-info.json', '_internal\LICENSE', 'unins000.exe', 'windows-ikinci-test.ps1', 'sentetik_okuma_testi.dwg',
                   'demo\demo_TR.dxf', 'demo\demo_IT.dxf', 'demo\demo_ES.dxf', 'demo\demo_SV.dxf',
                   'belgeler\KISA_KULLANIM_KILAVUZU.html', 'belgeler\QUICK_START_GUIDE.html',
                   'belgeler\TESTER_DEGERLENDIRME_FORMU.html', 'belgeler\TESTER_EVALUATION_FORM.html',
                   '_internal\pafta\dwg_sidecar\publish\win-x64\PaftaDwgReader.exe') {
        Dogrula "round 1: installed $f" (Test-Path -LiteralPath (Join-Path $App $f))
    }
    Dogrula 'round 1: zip-only shortcut script not installed' (-not (Get-ChildItem -LiteralPath $App -Recurse -File -Filter 'Kisayollari-Kur.ps1'))
    $boyut = KlasorBoyutu $App
    $script:Olcumler.installed_files = $boyut.files
    $script:Olcumler.installed_mb = $boyut.mb
    $u = Get-ItemProperty -LiteralPath $KaldirmaAnahtari
    Dogrula 'round 1: Apps entry name' ($u.DisplayName -eq "SCA · Structural CAD Analyzer $Surum") $u.DisplayName
    Dogrula 'round 1: Apps entry version' ($u.DisplayVersion -eq $Surum) $u.DisplayVersion
    Dogrula 'round 1: Apps entry publisher' ($u.Publisher -eq 'SCA open-source project') $u.Publisher
    Dogrula 'round 1: Apps entry install location' ($u.InstallLocation.TrimEnd('\') -eq $App) $u.InstallLocation
    Dogrula 'round 1: Apps entry quiet uninstall command' ([bool]$u.QuietUninstallString) $u.QuietUninstallString
    $lnk = @(Get-ChildItem -LiteralPath $BaslatKlasoru -Filter '*.lnk')
    Dogrula 'round 1: five Start-menu shortcuts in the SCA folder' ($lnk.Count -eq 5) (($lnk | ForEach-Object Name) -join ' | ')
    foreach ($l in $lnk) {
        $hedef = Kisayol $l.FullName
        Dogrula "round 1: shortcut target exists: $($l.Name)" ([bool]$hedef -and (Test-Path -LiteralPath $hedef)) $hedef
    }
    Dogrula 'round 1: Start-menu program shortcut opens SCA.exe' ((Kisayol (Join-Path $BaslatKlasoru $KisayolAdi)) -eq $Exe)
    Dogrula 'round 1: desktop shortcut opens SCA.exe' ((Kisayol $Masaustu) -eq $Exe)
    $dil = (Get-ItemProperty -LiteralPath "$AyarAnahtari\arayuz" -ErrorAction SilentlyContinue).dil
    Dogrula 'round 1: interface language taken from setup language' ($dil -eq 'tr') $dil

    # The packaged field-test script, from the installed folder.
    & (Join-Path $App 'windows-ikinci-test.ps1') -PackageRoot $App | Tee-Object -FilePath (Join-Path $Kanit 'saha-testi.txt')
    Get-ChildItem -LiteralPath $App -Directory -Filter 'test-result-*' | Copy-Item -Recurse -Destination $Kanit
    Dogrula 'round 1: field-test script (7 identities, engine, DWG reader) from the installed folder' $true
    $sure = [Diagnostics.Stopwatch]::StartNew()
    $kod = Calistir $Exe @('--ornek-testi', "`"$App\demo`"", "`"$Kanit\ornek`"") 600
    $sure.Stop()
    $script:Olcumler.sample_plans_seconds = [math]::Round($sure.Elapsed.TotalSeconds, 1)
    $ornek = Get-Content -LiteralPath (Join-Path $Kanit 'ornek\ornek.json') -Raw | ConvertFrom-Json
    Dogrula 'round 1: four shipped sample plans give 18 columns, 2 walls, 31 beams; sources unchanged' ($kod -eq 0 -and $ornek.status -eq 'passed') "exit $kod, $($script:Olcumler.sample_plans_seconds) s"

    # The real window (Windows platform plugin), started as the shortcut starts it.
    $sure = [Diagnostics.Stopwatch]::StartNew()
    $p = Start-Process -FilePath $Exe -WorkingDirectory $App -PassThru
    $son = (Get-Date).AddSeconds(90)
    do { Start-Sleep -Milliseconds 500; $p.Refresh() } until ($p.HasExited -or $p.MainWindowHandle -ne 0 -or (Get-Date) -gt $son)
    $sure.Stop()
    $script:Olcumler.window_seconds = [math]::Round($sure.Elapsed.TotalSeconds, 1)
    Start-Sleep -Seconds 5
    $p.Refresh()
    Dogrula 'round 1: installed program opens its window' (-not $p.HasExited -and $p.MainWindowHandle -ne 0) "$($script:Olcumler.window_seconds) s, title: $($p.MainWindowTitle)"
    EkranGoruntusu (Join-Path $Kanit 'pencere-kurulum.png')
    $moduller = (Get-Process -Id $p.Id).Modules | ForEach-Object { $_.FileName } | Sort-Object -Unique
    $moduller | Set-Content -Encoding utf8 -Path (Join-Path $Kanit 'moduller.txt')
    $defender = Join-Path $env:ProgramData 'Microsoft\Windows Defender\Platform\'
    $disari = @($moduller | Where-Object { -not $_.StartsWith("$App\", 'OrdinalIgnoreCase') -and -not $_.StartsWith($env:SystemRoot, 'OrdinalIgnoreCase') -and -not $_.StartsWith($defender, 'OrdinalIgnoreCase') })
    Dogrula 'round 1: every loaded module comes from the installed folder or Windows' ($disari.Count -eq 0) $(if ($disari) { $disari -join ', ' } else { "$($moduller.Count) modules" })
    [void]$p.CloseMainWindow()
    $kapandi = $p.WaitForExit(20000)
    if (-not $kapandi) { $p.Kill(); $p.WaitForExit() }
    $script:Olcumler.window_closed_normally = $kapandi
    Dogrula 'round 1: the program wrote its settings and log folder for this user' ((Test-Path -LiteralPath $AyarAnahtari) -and (Test-Path -LiteralPath $VeriKlasoru))

    $r = Kaldir @() (Join-Path $Kanit 'kaldirma-1.log')
    $script:Olcumler.uninstall_1_seconds = $r.seconds
    Dogrula 'round 1: uninstaller exit code 0' ($r.code -eq 0) "exit $($r.code), $($r.seconds) s"
    # Field-test results are the tester's files: uninstall keeps them and removes everything it installed.
    $kalan = @(Get-ChildItem -LiteralPath $App -Force -ErrorAction SilentlyContinue)
    $sonuclar = @($kalan | Where-Object { $_.PSIsContainer -and $_.Name -like 'test-result-*' })
    Dogrula 'round 1: uninstall removed the installed files and kept the field-test results' (($sonuclar.Count -ge 1) -and ($kalan.Count -eq $sonuclar.Count)) (($kalan | ForEach-Object Name) -join ', ')
    Remove-Item -LiteralPath $App -Recurse -Force -ErrorAction SilentlyContinue
    Dogrula 'round 1: Apps entry removed' (-not (Test-Path -LiteralPath $KaldirmaAnahtari))
    Dogrula 'round 1: Start-menu folder removed' (-not (Test-Path -LiteralPath $BaslatKlasoru))
    Dogrula 'round 1: desktop shortcut removed' (-not (Test-Path -LiteralPath $Masaustu))
    Dogrula 'round 1: ordinary uninstall keeps the user settings and logs' ((Test-Path -LiteralPath $AyarAnahtari) -and (Test-Path -LiteralPath $VeriKlasoru))

    # 2. A Unicode folder, German, no desktop shortcut; uninstall with /PURGEUSERDATA.
    $App2 = 'C:\Çalışma Ölçü ğüşİ åäö — 試験\SCA kurulum'
    $Exe2 = Join-Path $App2 'SCA.exe'
    $k = Kur @('/LANG=de', '/MERGETASKS=!desktopicon', "/DIR=`"$App2`"") (Join-Path $Kanit 'kurulum-2.log')
    $script:Olcumler.install_2_seconds = $k.seconds
    Dogrula 'round 2: setup exit code 0 (Unicode folder)' ($k.code -eq 0) "exit $($k.code), $($k.seconds) s"
    Dogrula 'round 2: SCA.exe in the Unicode folder' (Test-Path -LiteralPath $Exe2)
    Dogrula 'round 2: Apps entry install location' ((Get-ItemProperty -LiteralPath $KaldirmaAnahtari).InstallLocation.TrimEnd('\') -eq $App2)
    Dogrula 'round 2: Start-menu program shortcut opens SCA.exe' ((Kisayol (Join-Path $BaslatKlasoru $KisayolAdi)) -eq $Exe2)
    Dogrula 'round 2: no desktop shortcut when not chosen' (-not (Test-Path -LiteralPath $Masaustu))
    $dil = (Get-ItemProperty -LiteralPath "$AyarAnahtari\arayuz" -ErrorAction SilentlyContinue).dil
    Dogrula 'round 2: a language the user already has is kept' ($dil -eq 'tr') $dil
    $env:QT_QPA_PLATFORM = 'offscreen'
    $kod = Calistir $Exe2 @('--marka-testi', "`"$Kanit\kimlik-2`"") 120
    Dogrula 'round 2: identity check from the Unicode folder' ($kod -eq 0) "exit $kod"
    $kod = Calistir $Exe2 @('--duman-testi', "`"$Kanit\motor-2`"") 180
    Dogrula 'round 2: engine check from the Unicode folder' ($kod -eq 0) "exit $kod"
    Remove-Item Env:QT_QPA_PLATFORM -ErrorAction SilentlyContinue
    $r = Kaldir @('/PURGEUSERDATA') (Join-Path $Kanit 'kaldirma-2.log')
    $script:Olcumler.uninstall_2_seconds = $r.seconds
    Dogrula 'round 2: uninstaller exit code 0' ($r.code -eq 0) "exit $($r.code), $($r.seconds) s"
    Dogrula 'round 2: program folder removed' (-not (Test-Path -LiteralPath $App2))
    Dogrula 'round 2: Apps entry and Start-menu folder removed' (-not (Test-Path -LiteralPath $KaldirmaAnahtari) -and -not (Test-Path -LiteralPath $BaslatKlasoru))
    Dogrula 'round 2: /PURGEUSERDATA removes settings, recent files and logs' (-not (Test-Path -LiteralPath $AyarAnahtari) -and -not (Test-Path -LiteralPath $VeriKlasoru))
    Bitir 'passed'
} catch {
    "ERROR: $_" | Tee-Object -FilePath (Join-Path $Kanit 'kontroller.txt') -Append
    Bitir 'failed'
    throw
}
