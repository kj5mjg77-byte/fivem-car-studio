@echo off
chcp 65001 >nul
title Build FiveM Car Studio (.EXE)
cd /d "%~dp0"

echo ============================================================
echo   FiveM Car Studio — Standalone Windows .EXE Builder
echo ============================================================
echo.

where python >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Python 3.11+ is not installed or not in PATH!
    echo Download from https://www.python.org/downloads/
    pause
    exit /b 1
)

if not exist ".venv" (
    echo [1/3] Creating virtual environment...
    python -m venv .venv
)

call .venv\Scripts\activate.bat

echo [2/3] Installing requirements + pywebview + PyInstaller...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt pywebview pyinstaller

echo [3/3] Building standalone FiveMCarStudio.exe...
pyinstaller --noconfirm --clean FiveMCarStudio.spec

if exist "dist\FiveMCarStudio.exe" (
    echo.
    echo ============================================================
    echo   [DONE] Your EXE is ready at:
    echo   %CD%\dist\FiveMCarStudio.exe
    echo ============================================================
    explorer "dist"
) else (
    echo.
    echo [ERROR] Build failed. Check the output above for details.
)
pause
