param([switch]$DownloadModels)
$ErrorActionPreference = 'Stop'
$repo = Split-Path -Parent $PSScriptRoot
Push-Location $repo
try {
    if (-not (Test-Path -LiteralPath '.venv/Scripts/python.exe')) {
        py -3.12 -m venv .venv
        if ($LASTEXITCODE -ne 0) { throw 'Python 3.12 is required.' }
    }
    & ./.venv/Scripts/python.exe -m pip install -r requirements-app.txt
    if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed.' }
    if (-not (Test-Path -LiteralPath '.env')) {
        Copy-Item -LiteralPath '.env.example' -Destination '.env'
    }
    if ($DownloadModels) {
        & ./.venv/Scripts/python.exe scripts/prepare_demo_models.py --download-authorized
        if ($LASTEXITCODE -ne 0) { throw 'Model preparation failed.' }
    }
    & ./.venv/Scripts/python.exe -m pip check
} finally { Pop-Location }
