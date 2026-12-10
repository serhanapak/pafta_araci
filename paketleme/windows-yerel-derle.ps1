# Run manually on Windows. Builds a local review ZIP; never publishes or signs.
param([string]$PythonVersion = '3.14')
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
if (Test-Path 'dist/SCA') { throw 'Use a fresh extracted source directory to preserve earlier builds.' }
function Native([scriptblock]$Command) {
    & $Command
    if ($LASTEXITCODE -ne 0) { throw "Native command failed with exit $LASTEXITCODE" }
}
Native { py "-$PythonVersion" -m venv .venv-yayin }
$python = (Resolve-Path '.venv-yayin/Scripts/python.exe').Path
Native { & $python -m pip install -e '.[gui,dev]' pyinstaller pip-audit }
Native { & $python -m pytest -p no:cacheprovider -q }
Native { dotnet publish pafta/dwg_sidecar/PaftaDwgReader.csproj -c Release -r win-x64 --self-contained true -p:PublishSingleFile=true -o pafta/dwg_sidecar/publish/win-x64 }
# Runtime package notices, without copying SDK binaries or SDK-only files.
$runtimeRoot = Join-Path $HOME '.nuget/packages/microsoft.netcore.app.runtime.win-x64'
$noticePaths = @(Get-ChildItem $runtimeRoot -Recurse -File | Where-Object { $_.Name -match '^(LICENSE|THIRD-PARTY-NOTICES|ThirdPartyNotices)(\.txt)?$' })
if ($noticePaths.Count -eq 0) { throw 'Review required: .NET runtime notices were not found.' }
$noticeTarget = 'pafta/dwg_sidecar/publish/win-x64/runtime-notices'
New-Item -ItemType Directory -Force $noticeTarget | Out-Null
$index = 0
foreach ($notice in $noticePaths) { Copy-Item $notice.FullName (Join-Path $noticeTarget ("$index-" + $notice.Name)); $index++ }
Native { & $python -m PyInstaller --noconfirm paketleme/sca.spec }
Native { dotnet run --project paketleme/deneme_dwg/DenemeDwg.csproj -c Release -- "$(Get-Location)/dist/SCA/sentetik_okuma_testi.dwg" }
Native { & $python ornek_pafta/demo/uret.py }
New-Item -ItemType Directory -Force dist/SCA/demo | Out-Null
Copy-Item ornek_pafta/demo/demo_*.dxf dist/SCA/demo/
Copy-Item paketleme/windows-ikinci-test.ps1 dist/SCA/
Copy-Item docs/windows_ikinci_bagimsiz_test.md dist/SCA/OKU.md
Native { & $python paketleme/derleme_bilgisi.py dist/SCA/build-info.json }
Native { & $python paketleme/onfiltre_duman_testi.py dist/SCA/SCA.exe }
# Windows child console handle, timeout, errors and bundled reader test.
$exe = (Resolve-Path dist/SCA/SCA.exe).Path
$evidence = Join-Path (Get-Location) 'dist/helper-evidence'
$fixture = (Resolve-Path dist/SCA/sentetik_okuma_testi.dwg).Path
$p = Start-Process $exe -ArgumentList '--yardimci-surec-testi', "`"$python`"", "`"$fixture`"", "`"$evidence`"" -PassThru
if (-not $p.WaitForExit(120000)) { $p.Kill(); throw 'Helper check timed out' }
$p.Refresh()
if ($p.ExitCode -ne 0) { throw 'Helper check failed' }
& paketleme/windows-ikinci-test.ps1 -PackageRoot dist/SCA
Native { & $python -m pip freeze --exclude-editable } | Set-Content dist/resolved-build-requirements.txt
Native { & '.venv-yayin/Scripts/pip-audit.exe' -r dist/resolved-build-requirements.txt --format json --output dist/security-audit.json }
Copy-Item dist/resolved-build-requirements.txt dist/SCA/
# All evidence kept outside the user application folder except build info.
Compress-Archive -Path dist/SCA -DestinationPath dist/SCA-win-x64-local-review.zip
$hash = (Get-FileHash dist/SCA-win-x64-local-review.zip -Algorithm SHA256).Hash.ToLowerInvariant()
"$hash  SCA-win-x64-local-review.zip" | Set-Content -Encoding ascii dist/SCA-win-x64-local-review.zip.sha256
Write-Output 'Local unsigned review ZIP created; desktop/manual checks still required. No release was published.'
