@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"

echo ============================================================
echo   KHOI CHAY YOUTUBE BATCH DOWNLOADER
echo ============================================================

set "PY_CMD="
where py >nul 2>&1
if not errorlevel 1 (
    set "PY_CMD=py"
) else (
    where python >nul 2>&1
    if not errorlevel 1 (
        set "PY_CMD=python"
    )
)

if "%PY_CMD%"=="" (
    echo [LOI] Khong tim thay Python tren may.
    echo Hay cai Python 3.10+ tai https://www.python.org/downloads/
    echo va tich chon "Add python.exe to PATH", sau do chay lai file nay.
    echo.
    pause
    exit /b 1
)

%PY_CMD% -c "import yt_dlp, customtkinter, imageio_ffmpeg" >nul 2>&1
if errorlevel 1 (
    echo [CAI DAT] Dang cai thu vien tu requirements.txt...
    %PY_CMD% -m pip install -r "%~dp0requirements.txt"
    if errorlevel 1 (
        echo.
        echo [LOI] Cai thu vien that bai. Hay kiem tra ket noi mang va thu lai.
        pause
        exit /b 1
    )
    echo.
)

echo Dang mo giao dien ung dung...
%PY_CMD% "%~dp0main.py"
if errorlevel 1 (
    echo.
    echo [LOI] Ung dung ket thuc voi ma loi %errorlevel%.
    pause
)

endlocal
