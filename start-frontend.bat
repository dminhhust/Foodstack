@echo off
REM ============================================================
REM  FoodStack — Frontend Launcher (Windows)
REM  Run AFTER start-backend.bat is up
REM ============================================================

cd /d "%~dp0main-app\frontend"

echo.
echo ============================================================
echo  FoodStack Frontend  (Vite + React)
echo ============================================================
echo.

REM Detect laptop LAN IP for the share URL
for /f "tokens=2 delims=:" %%a in ('ipconfig ^| findstr /R /C:"IPv4 Address"') do (
    set MYIP=%%a
)

echo Installing / verifying npm packages...
call npm install --silent

echo.
echo  ✅ Starting dev server ...
echo.
echo  ┌─────────────────────────────────────────────────┐
echo  │  Share THIS link with users on the same WiFi:  │
echo  │                                                 │
echo  │    http:%MYIP%:5173                │
echo  │                                                 │
echo  │  (also accessible at http://localhost:5173)     │
echo  └─────────────────────────────────────────────────┘
echo.

call npm run dev

pause
