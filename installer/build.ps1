param(
    [string]$Version = "1.0.0",
    [string]$Python = "python"
)
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$Build = Join-Path $Root "build\installer"
$Compiler = @(
    (Join-Path $env:LOCALAPPDATA "Programs\Inno Setup 6\ISCC.exe"),
    "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe",
    "$env:ProgramFiles\Inno Setup 6\ISCC.exe"
) | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
if (-not $Compiler) { throw "Install Inno Setup 6 before building." }
New-Item -ItemType Directory -Force -Path $Build | Out-Null
Push-Location $Root
try {
    $Assets = Join-Path $Root "video_assets"
    & $Python -m PyInstaller --noconfirm --clean --onedir --windowed --name VolleyStats --collect-all customtkinter --exclude-module imageio_ffmpeg --add-data "${Assets};video_assets" --distpath "$Build\dist" --workpath "$Build\work" --specpath "$Build" volley_scout_improved.py
    if ($LASTEXITCODE -ne 0) { throw "PyInstaller failed." }
    & $Python installer\collect_notices.py "$Build\notices"
    if ($LASTEXITCODE -ne 0) { throw "License collection failed." }
    & $Compiler "/DAppVersion=$Version" installer\VolleyStats.iss
    if ($LASTEXITCODE -ne 0) { throw "Inno Setup failed." }
} finally {
    Pop-Location
}
