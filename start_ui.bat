@echo off
echo ========================================
echo   SuryaVerify AI - Web UI Launcher
echo ========================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python and try again.
    pause
    exit /b 1
)

REM Check if Streamlit is installed
python -c "import streamlit" >nul 2>&1
if errorlevel 1 (
    echo ERROR: Streamlit is not installed
    echo Installing Streamlit...
    pip install streamlit
    if errorlevel 1 (
        echo ERROR: Failed to install Streamlit
        echo Please run: pip install -r requirements.txt
        pause
        exit /b 1
    )
)

echo Starting Streamlit server...
echo.
echo Waiting for server to start...
echo.

REM Start Streamlit in background and wait a moment
start /B python -m streamlit run app.py --server.headless true --server.port 8501

REM Wait for server to be ready
timeout /t 5 /nobreak >nul 2>&1

REM Check if port is listening
netstat -ano | findstr :8501 >nul 2>&1
if errorlevel 1 (
    echo ERROR: Server failed to start on port 8501
    echo Please check for errors above
    pause
    exit /b 1
)

echo Server is running!
echo.
echo Opening browser at http://localhost:8501
echo.
echo Press Ctrl+C in this window to stop the server
echo.

REM Open browser
start http://localhost:8501

REM Keep window open
pause
