@echo off
REM Deltacubes Recruitment Portal Setup Script for Windows
REM This script sets up the development environment

echo 🚀 Setting up Deltacubes Recruitment Portal...
echo.

REM Check if Node.js is installed
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Node.js is not installed. Please install Node.js 16+ from https://nodejs.org/
    pause
    exit /b 1
)

echo [INFO] Node.js version: 
node --version

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed. Please install Python 3.8+ from https://python.org/
    pause
    exit /b 1
)

echo [INFO] Python version: 
python --version

REM Install frontend dependencies
echo [INFO] Installing frontend dependencies...
call npm install

if %errorlevel% neq 0 (
    echo [ERROR] Failed to install frontend dependencies
    pause
    exit /b 1
)

echo [INFO] Frontend dependencies installed ✓

REM Install backend dependencies
echo [INFO] Installing backend dependencies...
cd backend

REM Create virtual environment if it doesn't exist
if not exist "venv" (
    echo [INFO] Creating Python virtual environment...
    python -m venv venv
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Upgrade pip
python -m pip install --upgrade pip

REM Install requirements
pip install -r requirements.txt

if %errorlevel% neq 0 (
    echo [ERROR] Failed to install backend dependencies
    pause
    exit /b 1
)

echo [INFO] Backend dependencies installed ✓

REM Go back to root directory
cd ..

REM Create environment file if it doesn't exist
if not exist "backend\.env" (
    echo [INFO] Creating environment configuration...
    copy "backend\.env.example" "backend\.env"
    echo [WARNING] Please update backend\.env with your configuration
)

REM Create data directories
echo [INFO] Creating data directories...
if not exist "backend\uploads" mkdir "backend\uploads"
if not exist "backend\candidates" mkdir "backend\candidates"

echo [INFO] Data directories created ✓

REM Create initial database file if it doesn't exist
if not exist "backend\candidates.json" (
    echo [] > "backend\candidates.json"
    echo [INFO] Initial database file created ✓
)

echo.
echo 🎉 Setup completed successfully!
echo.
echo 📋 Next steps:
echo 1. Update backend\.env with your configuration
echo 2. Start the development servers:
echo    - Backend: cd backend ^&^& python app.py
echo    - Frontend: npm start
echo 3. Open http://localhost:3000 in your browser
echo.
echo 📚 Documentation:
echo - README.md - Complete project documentation
echo - QUICK_REFERENCE.md - Quick start guide
echo - HOSTINGER_DEPLOYMENT_GUIDE.md - Production deployment
echo.
echo 🆘 Need help? Check the documentation or create an issue on GitHub
echo.
pause