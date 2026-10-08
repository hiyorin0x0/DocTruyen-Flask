$ErrorActionPreference = 'Stop'
Push-Location -LiteralPath (Join-Path $PSScriptRoot 'backend')
try {
    & '.\venv\Scripts\python.exe' 'run.py'
    exit $LASTEXITCODE
} finally {
    Pop-Location
}
