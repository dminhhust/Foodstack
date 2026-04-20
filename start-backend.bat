@echo off
REM ============================================================
REM  FoodStack — Backend Launcher (Windows)
REM  Run this FIRST, before start-frontend.bat
REM ============================================================

cd /d "%~dp0main-app"

echo.
echo ============================================================
echo  FoodStack Backend  (FastAPI + Uvicorn)
echo ============================================================
echo.

REM Activate virtual environment if it exists
if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
) else if exist ".venv\Scripts\activate.bat" (
    call .venv\Scripts\activate.bat
) else (
    echo [WARN] No virtual environment found. Using system Python.
    echo        Run:  python -m venv venv  ^&^&  pip install -r backend\requirements.txt
    echo.
)

REM Show the laptop's LAN IP so you can tell remote users
echo Your LAN IP addresses:
for /f "tokens=2 delims=:" %%a in ('ipconfig ^| findstr /R /C:"IPv4 Address"') do (
    set IP=%%a
    echo   http:%%a:8000  (backend)
)
echo.

REM Start FastAPI on all interfaces (0.0.0.0) so the Vite proxy can reach it
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload

pause
