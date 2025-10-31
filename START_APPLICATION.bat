@echo off
echo ========================================
echo   Deltacubes Resume Parser
echo   Starting Application...
echo ========================================
echo.

echo [1/2] Starting Backend (Flask)...
start "Backend Server" cmd /c "cd backend && python app.py"
timeout /t 3 /nobreak >nul

echo [2/2] Starting Frontend (React)...
start "Frontend Server" cmd /c "npm start"

echo.
echo ========================================
echo   Application Starting!
echo ========================================
echo.
echo Backend:  http://localhost:5000
echo Frontend: http://localhost:3000
echo.
echo Resume Parser: http://localhost:3000/resume-parser
echo.
echo Login: admin / admin123
echo.
echo Press any key to exit this window...
pause >nul
