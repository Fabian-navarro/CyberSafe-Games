<#
.SYNOPSIS
Builds a standalone Windows executable for CyberSafe Challenges along with
editable TOML scenario files in dist\CyberSafeChallenges\.

.DESCRIPTION
Requires the project virtual environment (.venv). Installs PyInstaller into
.venv if it is not already present, builds CyberSafeChallenges.exe using
cybersafe.spec, and copies the three TOML game files alongside the .exe.
The generated dist\ and build\ directories are git-ignored.
#>
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

$python = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $python)) {
    throw "Virtual environment not found at $python"
}

Write-Host "Checking PyInstaller installation..."
$hasPyInstaller = & $python -c "import importlib.util; print('1' if importlib.util.find_spec('PyInstaller') else '0')"
if ($hasPyInstaller.Trim() -ne "1") {
    Write-Host "Installing PyInstaller into .venv..."
    if (Get-Command uv -ErrorAction SilentlyContinue) {
        & uv pip install --python $python pyinstaller
    } else {
        & $python -m pip install pyinstaller
    }
    if ($LASTEXITCODE -ne 0) {
        throw "Failed to install PyInstaller."
    }
}

Write-Host "Building standalone CyberSafeChallenges.exe..."
$ErrorActionPreference = "Continue"
& $python -m PyInstaller --clean --noconfirm cybersafe.spec
$buildExit = $LASTEXITCODE
$ErrorActionPreference = "Stop"
if ($buildExit -ne 0) {
    throw "PyInstaller build failed with exit code $buildExit."
}

$releaseDir = Join-Path $PSScriptRoot "dist\CyberSafeChallenges"
New-Item -ItemType Directory -Force -Path $releaseDir | Out-Null
Move-Item -Force (Join-Path $PSScriptRoot "dist\CyberSafeChallenges.exe") (Join-Path $releaseDir "CyberSafeChallenges.exe")

foreach ($toml in @("chat_game.toml", "connections_game.toml", "sort_game.toml")) {
    Copy-Item -Force (Join-Path $PSScriptRoot "assets\$toml") (Join-Path $releaseDir $toml)
}

Write-Host "`nBuild complete! Release folder contents:"
Get-ChildItem $releaseDir | Select-Object Name, Length
