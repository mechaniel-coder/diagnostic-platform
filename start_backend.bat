@echo off
echo ========================================
echo   Starting Backend Server
echo ========================================
echo.
echo Server will start on: http://localhost:8000
echo Press Ctrl+C to stop the server
echo.

cd backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
