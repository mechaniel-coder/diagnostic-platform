@echo off
echo ========================================
echo   Diagnostic Platform - Full Setup
echo ========================================
echo.

echo [1/4] Checking System...
python diagnose_system.py
if errorlevel 1 (
    echo ERROR: System check failed!
    pause
    exit /b 1
)
echo.

echo [2/4] Installing Dependencies...
python -m pip install --upgrade pip
pip install -r backend\requirements.txt
if errorlevel 1 (
    echo ERROR: Dependency installation failed!
    pause
    exit /b 1
)
echo.

echo [3/4] Setting up Database...
cd backend
python -c "from app.database import init_db; init_db()"
cd ..
echo.

echo [4/4] Running Tests...
python test_quick.py
echo.

echo ========================================
echo   Setup Complete!
echo ========================================
echo.
echo To start the backend server, run:
echo   start_backend.bat
echo.
pause
