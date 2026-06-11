$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
$startDev = [System.IO.File]::ReadAllText((Join-Path $root "start-dev.ps1"))
$quickStartPath = Get-ChildItem -Path $root -Filter "*.bat" | Where-Object {
    [System.IO.File]::ReadAllText($_.FullName) -match "Quick Start"
} | Select-Object -First 1 -ExpandProperty FullName
$quickStart = [System.IO.File]::ReadAllText($quickStartPath)
$viteConfig = [System.IO.File]::ReadAllText((Join-Path $root "frontend\\vite.config.js"))

$failures = @()

if ($startDev -notmatch '\$backendPort = 8002' -or $startDev -notmatch '--port \$backendPort') {
    $failures += "start-dev.ps1 must define backendPort as 8002 and use it in the launch command"
}

if ($quickStart -notmatch 'set "BACKEND_URL=http://127.0.0.1:8002"' -or $quickStart -notmatch '--port 8002') {
    $failures += "一键启动项目.bat must point backend URL and launch command to 8002"
}

if ($viteConfig -notmatch "target: 'http://127.0.0.1:8002'") {
    $failures += "frontend/vite.config.js must proxy API traffic to 8002"
}

if ($failures.Count -gt 0) {
    $failures | ForEach-Object { Write-Error $_ }
    exit 1
}

Write-Host "Development ports are consistent."
