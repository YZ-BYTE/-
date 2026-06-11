@echo off
setlocal
title AI Movie Platform - Quick Start

set "ROOT_DIR=%~dp0"
set "BACKEND_DIR=%ROOT_DIR%backend"
set "FRONTEND_DIR=%ROOT_DIR%frontend"
set "PYTHON_EXE=%BACKEND_DIR%\venv\Scripts\python.exe"
set "BACKEND_URL=http://127.0.0.1:8003"
set "FRONTEND_URL=http://127.0.0.1:5174"

echo.
echo ========================================
echo   AI Movie Platform - Quick Start
echo ========================================
echo.

if not exist "%PYTHON_EXE%" (
    echo [ERROR] Backend virtual environment not found:
    echo %PYTHON_EXE%
    echo.
    echo Please initialize the backend environment first.
    pause
    exit /b 1
)

if not exist "%FRONTEND_DIR%\node_modules" (
    echo [ERROR] Frontend dependencies not found:
    echo %FRONTEND_DIR%\node_modules
    echo.
    echo Please run: npm.cmd install
    pause
    exit /b 1
)

echo [0/4] Cleaning old processes on ports 8003 and 5174...
for %%P in (8003 5174) do (
    for /f "tokens=5" %%I in ('netstat -ano ^| findstr /R /C:":%%P .*LISTENING"') do (
        taskkill /PID %%I /F >nul 2>nul
    )
)
timeout /t 1 /nobreak >nul

echo [1/4] Starting backend...
start "AI Movie Platform - Backend" cmd /k "cd /d ""%BACKEND_DIR%"" && ""%PYTHON_EXE%"" -m uvicorn app.main:app --host 127.0.0.1 --port 8003 --reload"

echo [2/4] Starting frontend...
start "AI Movie Platform - Frontend" cmd /k "cd /d ""%FRONTEND_DIR%"" && npm.cmd run dev -- --host 127.0.0.1 --port 5174"

echo [3/4] Waiting for website to become available...
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
  "$ready = $false; for ($i = 0; $i -lt 60; $i++) { try { Invoke-WebRequest -Uri '%FRONTEND_URL%' -UseBasicParsing -TimeoutSec 2 | Out-Null; $ready = $true; break } catch { Start-Sleep -Milliseconds 1000 } }; if (-not $ready) { exit 1 }"

if errorlevel 1 (
    echo [WARN] Website did not respond in time.
    echo You can still open it manually:
    echo %FRONTEND_URL%
    echo.
    pause
    exit /b 1
)

echo [4/4] Opening website...
start "" "%FRONTEND_URL%"

echo.
echo Started:
echo Frontend: %FRONTEND_URL%
echo Backend:  %BACKEND_URL%
echo API Docs: %BACKEND_URL%/docs
echo.
echo The website has been opened automatically.
echo Close the frontend/backend terminal windows to stop the services.
echo.
pause

endlocal
