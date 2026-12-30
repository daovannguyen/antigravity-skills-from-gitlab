@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"

set "VENV_DIR=.venv"
set "VENV_PY=%VENV_DIR%\Scripts\python.exe"
set "VENV_PYW=%VENV_DIR%\Scripts\pythonw.exe"

if not exist "%VENV_PY%" call :setup_venv
if errorlevel 1 exit /b 1

"%VENV_PY%" -c "import yt_dlp" >nul 2>&1
if errorlevel 1 (
    echo Dang cai bo sung thu vien yt-dlp...
    "%VENV_PY%" -m pip install -r requirements.txt
    if errorlevel 1 (
        echo [LOI] Khong the cai dat yt-dlp.
        pause
        exit /b 1
    )
)

if exist "%VENV_PYW%" (
    start "" "%VENV_PYW%" app.py
) else (
    "%VENV_PY%" app.py
)
exit /b 0

:setup_venv
echo [1/3] Dang tim Python 3.9+ tren may...
set "SYS_PY="

py -3 -c "import sys; assert sys.hexversion >= 0x03090000" >nul 2>&1
if not errorlevel 1 (
    set "SYS_PY=py -3"
) else (
    python -c "import sys; assert sys.hexversion >= 0x03090000" >nul 2>&1
    if not errorlevel 1 set "SYS_PY=python"
)

if not defined SYS_PY (
    echo.
    echo [LOI] Khong tim thay Python 3.9 tro len tren may Windows nay.
    echo Vui long tai va cai dat Python tai: https://www.python.org/downloads/
    echo Luu y: Tick chon "Add python.exe to PATH" trong qua trinh cai dat.
    echo.
    pause
    exit /b 1
)

echo [2/3] Dang tao moi truong ao .venv...
%SYS_PY% -m venv "%VENV_DIR%"
if errorlevel 1 (
    echo [LOI] Khong the tao moi truong ao .venv.
    pause
    exit /b 1
)

echo [3/3] Dang cai dat thu vien yt-dlp...
"%VENV_PY%" -m pip install --upgrade pip >nul 2>&1
"%VENV_PY%" -m pip install -r requirements.txt
if errorlevel 1 (
    echo [LOI] Cai dat thu vien that bai. Vui long kiem tra ket noi mang.
    pause
    exit /b 1
)
exit /b 0
