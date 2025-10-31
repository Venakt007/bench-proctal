@echo off
echo ========================================
echo   CLEARING ALL CACHES AND RESTARTING
echo ========================================
echo.

echo [1/5] Stopping all processes...
taskkill /F /IM node.exe 2>nul
taskkill /F /IM python.exe 2>nul
timeout /t 2 /nobreak >nul

echo [2/5] Deleting build cache...
if exist "build" rmdir /s /q build
if exist "node_modules\.cache" rmdir /s /q node_modules\.cache
echo Cache cleared!

echo [3/5] Starting Backend...
start "Backend Server" cmd /c "cd backend && python app.py"
timeout /t 3 /nobreak >nul

echo [4/5] Starting Frontend (Fresh Build)...
start "Frontend Server" cmd /c "set GENERATE_SOURCEMAP=false && npm start"
timeout /t 5 /nobreak >nul

echo [5/5] Opening browser...
timeout /t 10 /nobreak >nul
start http://localhost:3000/resume-parser

echo.
echo ========================================
echo   IMPORTANT: IN YOUR BROWSER
echo ========================================
echo.
echo 1. Press Ctrl + Shift + Delete
echo 2. Select "Cached images and files"
echo 3. Click "Clear data"
echo 4. OR Press Ctrl + Shift + R (Hard Refresh)
echo.
echo Login: admin / admin123
echo.
echo You MUST see:
echo - Colorful banner "NEW VERSION LOADED"
echo - Two tabs with purple gradient background
echo - Debug info showing "Version: 3.0"
echo.
echo If you don't see these, press Ctrl + Shift + R again!
echo.
pause
