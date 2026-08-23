@echo off
title Smart Medicine Assistant
cd /d "%~dp0"

echo ==========================================
echo     SMART MEDICINE ASSISTANT
echo ==========================================
echo.

set "PYTHON="

if exist ".venv\Scripts\python.exe" set "PYTHON=.venv\Scripts\python.exe"
if not defined PYTHON if exist "venv\Scripts\python.exe" set "PYTHON=venv\Scripts\python.exe"

if not defined PYTHON (
    where py >nul 2>&1
    if %errorlevel%==0 set "PYTHON=py -3"
)

if not defined PYTHON (
    where python >nul 2>&1
    if %errorlevel%==0 set "PYTHON=python"
)

if not defined PYTHON (
    echo Python was not found.
    echo Install Python 3.11 and enable "Add Python to PATH".
    echo Then double-click run.bat again.
    pause
    exit /b 1
)

echo Starting Smart Medicine Assistant...
echo Open: http://127.0.0.1:5000
echo Keep this window open while using the app.
echo.

timeout /t 2 /nobreak >nul
start "" http://127.0.0.1:5000

%PYTHON% app.py

echo.
echo Server stopped.
pause
