$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$backendDir = Join-Path $root "backend"
$frontendDir = Join-Path $root "frontend"
$pythonExe = Join-Path $backendDir "venv\Scripts\python.exe"
$npmCandidates = @(
    (Join-Path $env:ProgramFiles "nodejs\npm.cmd"),
    "D:\应用\vibeCoding_AI\npm.cmd"
)
$npmExe = $null
$backendPort = 8003
$frontendPort = 5174

if (-not (Test-Path $pythonExe)) {
    Write-Error "未找到后端虚拟环境：$pythonExe"
}

if (-not (Test-Path (Join-Path $frontendDir "node_modules"))) {
    Write-Error "未找到前端依赖目录：$frontendDir\node_modules，请先运行 npm.cmd install"
}

foreach ($candidate in $npmCandidates) {
    if ($candidate -and (Test-Path $candidate)) {
        $npmExe = $candidate
        break
    }
}

if (-not $npmExe) {
    Write-Error "未找到 npm.cmd，请确认 Node.js 已正确安装。"
}

Start-Process -FilePath $pythonExe `
    -WorkingDirectory $backendDir `
    -ArgumentList "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "$backendPort"

Start-Process -FilePath $npmExe `
    -WorkingDirectory $frontendDir `
    -ArgumentList "run", "dev", "--", "--host", "127.0.0.1", "--port", "$frontendPort"

Write-Host ""
Write-Host "开发环境已启动" -ForegroundColor Green
Write-Host ("前端: http://127.0.0.1:{0}" -f $frontendPort)
Write-Host ("后端: http://127.0.0.1:{0}" -f $backendPort)
Write-Host ("文档: http://127.0.0.1:{0}/docs" -f $backendPort)
Write-Host ""
Write-Host "已分别在两个新终端窗口中启动前后端服务。"
