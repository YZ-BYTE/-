# Dev Port Unification Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Unify local development startup and proxy configuration on backend port `8002` and frontend port `5173`.

**Architecture:** Keep the current startup flow intact, but remove hard-coded port drift across the PowerShell launcher, the quick-start batch launcher, and the Vite dev proxy. Add a small executable regression check that fails when those files disagree.

**Tech Stack:** PowerShell, Windows batch, Vite, Vitest-adjacent repo tooling

---

### Task 1: Add a failing port consistency check

**Files:**
- Create: `scripts/check-dev-ports.ps1`

- [ ] **Step 1: Write the failing check**

```powershell
$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
$startDev = Get-Content (Join-Path $root "start-dev.ps1") -Raw
$quickStart = Get-Content (Join-Path $root "一键启动项目.bat") -Raw
$viteConfig = Get-Content (Join-Path $root "frontend\\vite.config.js") -Raw

$failures = @()

if ($startDev -notmatch '--port 8002') {
    $failures += "start-dev.ps1 must start backend on 8002"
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
```

- [ ] **Step 2: Run check to verify it fails**

Run: `powershell -ExecutionPolicy Bypass -File .\scripts\check-dev-ports.ps1`
Expected: FAIL because the batch file and Vite proxy still reference the wrong backend ports.

### Task 2: Unify hard-coded ports

**Files:**
- Modify: `start-dev.ps1`
- Modify: `一键启动项目.bat`
- Modify: `frontend/vite.config.js`

- [ ] **Step 1: Update the launcher files and proxy target**

```powershell
# start-dev.ps1
$backendPort = 8002
$frontendPort = 5173
```

```bat
set "BACKEND_URL=http://127.0.0.1:8002"
echo [0/4] Cleaning old processes on ports 8002 and 5173...
start "AI Movie Platform - Backend" cmd /k "cd /d ""%BACKEND_DIR%"" && ""%PYTHON_EXE%"" -m uvicorn app.main:app --host 127.0.0.1 --port 8002 --reload"
```

```javascript
target: 'http://127.0.0.1:8002',
```

- [ ] **Step 2: Re-run the consistency check**

Run: `powershell -ExecutionPolicy Bypass -File .\scripts\check-dev-ports.ps1`
Expected: PASS with `Development ports are consistent.`

### Task 3: Verify live startup behavior

**Files:**
- Reuse: `scripts/check-dev-ports.ps1`

- [ ] **Step 1: Restart the dev services**

Run: `powershell -ExecutionPolicy Bypass -File .\start-dev.ps1`
Expected: frontend on `http://127.0.0.1:5173`, backend docs on `http://127.0.0.1:8002/docs`

- [ ] **Step 2: Verify HTTP responses**

Run:

```powershell
Invoke-WebRequest -Uri 'http://127.0.0.1:5173' -UseBasicParsing | Select-Object -ExpandProperty StatusCode
Invoke-WebRequest -Uri 'http://127.0.0.1:8002/docs' -UseBasicParsing | Select-Object -ExpandProperty StatusCode
```

Expected: both commands return `200`
