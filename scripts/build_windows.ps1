param([string]$Python = "python")
$ErrorActionPreference = "Stop"
Set-Location (Split-Path -Parent $PSScriptRoot)
& $Python -m PyInstaller --noconfirm --clean --onefile --windowed --name MC_Scout_Setup  --icon scout/web/scout.ico --add-data "scout/web:scout/web" --add-data "LICENSE:." --add-data "THIRD_PARTY_NOTICES.txt:." --exclude-module PIL --exclude-module numpy --exclude-module lxml scout_app.py
if ($LASTEXITCODE) { throw "Packaging failed" }
$hash = (Get-FileHash -Algorithm SHA256 dist/MC_Scout_Setup.exe).Hash.ToLower()
"$hash  MC_Scout_Setup.exe" | Set-Content -Encoding ascii dist/SHA256SUMS
