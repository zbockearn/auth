@echo off
setlocal EnableExtensions
cd /d "%~dp0"

echo ==========================================
echo Math AI Solver - Launcher
echo ==========================================
echo.

if not exist "venv\Scripts\activate.bat" (
    echo ERROR: Virtual environment not found.
    echo Please double-click install.bat first.
    pause
    exit /b 1
)

echo Activating virtual environment...
call "venv\Scripts\activate.bat"
if errorlevel 1 (
    echo ERROR: Failed to activate virtual environment.
    pause
    exit /b 1
)

echo Checking dependencies...
python -c "import gradio, groq, dotenv, sympy" >nul 2>nul
if errorlevel 1 (
    echo ERROR: Required dependencies are missing.
    echo Please double-click install.bat again or run update.bat.
    pause
    exit /b 1
)

if not exist ".env" (
    echo WARNING: .env was not found. Creating it from .env.example.
    copy ".env.example" ".env" >nul
    echo Please add your Groq API key to .env if you want AI explanations.
)

echo Starting Math AI Solver...
echo If your browser does not open automatically, go to http://127.0.0.1:7860
start "" cmd /c "timeout /t 4 /nobreak >nul ^& start http://127.0.0.1:7860"
python app.py
if errorlevel 1 (
    echo ERROR: Math AI Solver stopped with an error.
    pause
    exit /b 1
)

pause
