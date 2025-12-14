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

REM Start Streamlit (it will open browser automatically)
start "" python -m streamlit run app.py

REM Wait a moment for server to initialize
timeout /t 5 /nobreak >nul 2>&1

echo.
echo ========================================
echo   Server should be running now!
echo ========================================
echo.
echo If browser didn't open automatically, go to:
echo   http://localhost:8501
echo.
echo Press any key to stop the server...
pause >nul

REM Try to stop the server
taskkill /F /IM python.exe /FI "WINDOWTITLE eq *streamlit*" >nul 2>&1
