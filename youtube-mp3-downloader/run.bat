@echo off
setlocal EnableExtensions
chcp 65001 >nul
cd /d "%~dp0"

echo ==================================================
echo   YouTube MP3 Downloader - Khoi dong ung dung
echo ==================================================

set "PYTHON_CMD="

where py >nul 2>&1
if %ERRORLEVEL%==0 (
    py -3 -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>&1
    if %ERRORLEVEL%==0 set "PYTHON_CMD=py -3"
)

if not defined PYTHON_CMD (
    where python >nul 2>&1
    if %ERRORLEVEL%==0 (
        python -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>&1
        if %ERRORLEVEL%==0 set "PYTHON_CMD=python"
    )
)

if not defined PYTHON_CMD (
    echo [LOI] Khong tim thay Python 3.10 tro len tren may.
    echo Hay cai dat Python 3.10+ tu https://www.python.org/downloads/
    echo hoac chay lenh: winget install Python.Python.3.12
    echo ^(Nho tick "Add Python to PATH" khi cai dat^)
    pause
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    echo [1/3] Dang tao moi truong ao .venv ...
    %PYTHON_CMD% -m venv .venv
    if errorlevel 1 (
        echo [LOI] Khong the tao moi truong ao .venv.
        pause
        exit /b 1
    )
)

".venv\Scripts\python.exe" -c "import yt_dlp, customtkinter" >nul 2>&1
if errorlevel 1 (
    echo [2/3] Dang cai dat cac thu vien trong requirements.txt ...
    ".venv\Scripts\python.exe" -m pip install --upgrade pip >nul 2>&1
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
    if errorlevel 1 (
        echo [LOI] Cai dat thu vien that bai. Kiem tra ket noi mang va thu lai.
        pause
        exit /b 1
    )
)

echo [3/3] Dang mo giao dien YouTube MP3 Downloader ...
".venv\Scripts\python.exe" main.py
if errorlevel 1 (
    echo.
    echo [LOI] Ung dung dung dot ngot voi ma loi %ERRORLEVEL%.
    pause
    exit /b %ERRORLEVEL%
)

endlocal
