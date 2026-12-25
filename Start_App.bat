@echo off
chcp 65001 >nul
title FiveM Car Studio
cd /d "%~dp0"

where python >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Python 3 is not installed!
    echo Download Python 3.11+ from https://www.python.org/downloads/
    pause
    exit /b 1
)

if not exist ".venv" (
    echo [SETUP] Creating virtual environment and installing dependencies...
    python -m venv .venv
    call .venv\Scripts\activate.bat
    pip install --upgrade pip
    pip install -r requirements.txt
) else (
    call .venv\Scripts\activate.bat
)

echo [START] Launching FiveM Car Studio Desktop App...
python desktop_app.py
