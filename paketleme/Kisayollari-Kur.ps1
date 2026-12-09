# Run from the extracted application folder. Installs current-user shortcuts;
# it needs no administrator rights and never moves or edits drawings.
param([switch]$Desktop)
$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
$exe = Join-Path $root 'SCA.exe'
if (-not (Test-Path -LiteralPath $exe)) {
    # PyInstaller 6 places data in _internal alongside the executable.
    $root = Split-Path $root -Parent
    $exe = Join-Path $root 'SCA.exe'
}
if (-not (Test-Path -LiteralPath $exe)) { throw 'SCA.exe was not found. Extract the complete ZIP first.' }
$destinations = @([Environment]::GetFolderPath('Programs'))
if ($Desktop) { $destinations += [Environment]::GetFolderPath('Desktop') }
$shell = New-Object -ComObject WScript.Shell
foreach ($destination in $destinations) {
    $shortcut = $shell.CreateShortcut((Join-Path $destination 'Structural CAD Analyzer.lnk'))
    $shortcut.TargetPath = $exe
    $shortcut.WorkingDirectory = $root
    $shortcut.IconLocation = "$exe,0"
    $shortcut.Description = 'Structural CAD Analyzer'
    $shortcut.Save()
}
Write-Output 'Structural CAD Analyzer shortcuts installed for this user.'
