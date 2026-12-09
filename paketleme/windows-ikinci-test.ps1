param([string]$PackageRoot = $PSScriptRoot)
$ErrorActionPreference = 'Stop'
$exe = Join-Path $PackageRoot 'SCA.exe'
if (-not (Test-Path -LiteralPath $exe)) { throw 'SCA.exe missing. Pass the extracted application folder using -PackageRoot.' }
$exe = (Resolve-Path -LiteralPath $exe).Path
$result = Join-Path $PackageRoot ('test-result-' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
New-Item -ItemType Directory $result | Out-Null
$savedEnvironment = @{}
foreach ($key in @('QT_QPA_PLATFORM','SCA_AYAR_DOSYASI','SCA_DIL')) {
    $savedEnvironment[$key] = [Environment]::GetEnvironmentVariable($key, 'Process')
}
try {
$env:QT_QPA_PLATFORM = 'offscreen'
$env:SCA_AYAR_DOSYASI = Join-Path $result 'test-settings.ini'
function Run-Check([string[]]$Arguments, [int]$Seconds) {
    $p = Start-Process -FilePath $exe -ArgumentList $Arguments -PassThru
    if (-not $p.WaitForExit($Seconds * 1000)) { $p.Kill(); throw 'Packaged check timed out' }
    $p.Refresh()
    if ($p.ExitCode -ne 0) { throw "Packaged check failed: $($p.ExitCode)" }
}
foreach ($language in @('tr','en','de','fr','it','es','sv')) {
    $env:SCA_DIL = $language
    Run-Check @('--marka-testi', ('"' + (Join-Path $result $language) + '"')) 60
}
Run-Check @('--duman-testi', ('"' + $result + '"')) 120
$fixture = Join-Path $PackageRoot 'sentetik_okuma_testi.dwg'
$before = (Get-FileHash -LiteralPath $fixture -Algorithm SHA256).Hash
Run-Check @('--dwg-duman-testi', ('"' + $fixture + '"'), ('"' + (Join-Path $result 'dwg') + '"')) 120
if ((Get-FileHash -LiteralPath $fixture -Algorithm SHA256).Hash -ne $before) { throw 'Synthetic source changed' }
$info = (Get-Item -LiteralPath $exe).VersionInfo
$expected = (Get-Content (Join-Path $PackageRoot 'build-info.json') -Raw | ConvertFrom-Json).version
if ($info.ProductName -ne 'Structural CAD Analyzer' -or $info.ProductVersion -ne $expected -or $info.FileVersion -ne $expected) { throw 'Unexpected EXE metadata' }
$signature = Get-AuthenticodeSignature -LiteralPath $exe
[pscustomobject]@{ product=$info.ProductName; version=$info.ProductVersion; signature=[string]$signature.Status; sourceUnchanged=$true; status='passed'; visualDesktopTest='pending'; windowsVersion=[Environment]::OSVersion.VersionString } | ConvertTo-Json | Set-Content (Join-Path $result 'summary.json')
} finally {
    foreach ($key in $savedEnvironment.Keys) {
        [Environment]::SetEnvironmentVariable($key, $savedEnvironment[$key], 'Process')
    }
}
Write-Output "Automated checks passed: $result"
Write-Output 'Now open SCA.exe normally and complete the manual test document. These checks do not verify visible windows or engineering accuracy.'
