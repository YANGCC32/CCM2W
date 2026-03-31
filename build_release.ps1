Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $projectRoot

Write-Host "==> Generating icon assets"
python tools/generate_icon.py

Write-Host "==> Ensuring local Pandoc bundle"
python prepare_pandoc.py

Write-Host "==> Building release executable"
pyinstaller --noconfirm --clean CCM2W.release.spec

Write-Host "==> Release build completed: dist\\CCM2W.exe"
