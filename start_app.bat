@echo off
echo 🚀 Starting LinkedIn Post Generator with Style Management
echo ========================================================

echo.
echo Starting Backend Server (Python FastAPI)...
start "Backend Server" cmd /k "python main.py"

echo.
echo Waiting for backend to start...
timeout /t 3 /nobreak > nul

echo.
echo Starting Frontend Server (React)...
start "Frontend Server" cmd /k "npm start"

echo.
echo ✅ Both servers are starting up!
echo.
echo 📱 Frontend: http://localhost:3000
echo 🔧 Backend API: http://localhost:8000
echo.
echo Press any key to exit this window...
pause > nul

