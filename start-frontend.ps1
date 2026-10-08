$ErrorActionPreference = 'Stop'
Push-Location -LiteralPath (Join-Path $PSScriptRoot 'angular-frontend')
try {
    & pnpm start
    exit $LASTEXITCODE
} finally {
    Pop-Location
}
