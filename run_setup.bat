@echo off
echo ========================================
echo   Running Setup
echo ========================================
echo.

echo Installing Dependencies...
python -m pip install --upgrade pip
pip install -r backend\requirements.txt
if errorlevel 1 (
    echo ERROR: Dependency installation failed!
    pause
    exit /b 1
)
echo.

echo Setting up Database...
cd backend
python -c "from app.database import init_db; init_db()"
cd ..
echo.

echo ========================================
echo   Setup Complete!
echo ========================================
pause
