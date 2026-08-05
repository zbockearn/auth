@echo off
setlocal EnableExtensions
cd /d "%~dp0"

echo ==========================================
echo Math AI Solver - Updater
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

echo Upgrading pip...
python -m pip install --upgrade pip
if errorlevel 1 (
    echo ERROR: Failed to upgrade pip.
    pause
    exit /b 1
)

echo Upgrading installed packages...
python -m pip list --outdated --format=json > "%TEMP%\math_ai_outdated.json"
python -c "import json, pathlib, subprocess, sys; data=json.loads(pathlib.Path(r'%TEMP%\math_ai_outdated.json').read_text() or '[]'); [subprocess.check_call([sys.executable, '-m', 'pip', 'install', '--upgrade', p['name']]) for p in data]"
if errorlevel 1 (
    echo ERROR: Failed while upgrading packages.
    pause
    exit /b 1
)

echo Reinstalling requirements if needed...
python -m pip install --upgrade -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to reinstall requirements.
    pause
    exit /b 1
)

echo.
echo Update Complete
pause
